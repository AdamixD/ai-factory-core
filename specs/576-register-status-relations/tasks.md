---

description: "Tasks of one-word register statuses and the Relations column (#576, #574)"
---

# Tasks: One-word register statuses and a Relations column (#576, #574)

**Input**: Design documents from `specs/576-register-status-relations/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/dashboard-registers.md, quickstart.md

**Tests**: requested by the spec (FR-012) and by the issues: unit tests for the splitter, the CI rule, the
contract and the app rules; the e2e scenarios and visual baselines of the register pages.

**Organization**: by user story; US1 (Bug #574 in the contract) and US2 (the register and its CI rule)
share the splitter of Phase 2.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: US1, US2, US3 of spec.md

---

## Phase 1: Setup

- [X] T001 Confirm the baseline on this branch: `python3 scripts/ci/check_doc_ids.py`, `python3 -m unittest scripts/tests/test_check_doc_ids.py scripts/tests/test_factory_dashboard.py` and `npm --prefix dashboard ci && npm --prefix dashboard test` pass before any change (record failures that exist on develop)

---

## Phase 2: Foundational (the shared splitter)

**Purpose**: one cell rule every reader uses (spec FR-001; research R1; data-model.md Register row.cells)

- [X] T002 Add `CELL_SPLIT`, `cells(line)` (split on `|` not preceded by `\`, outer pipes give no cell, cells stripped, `\|` kept) and `unescape(text)` (`\|` → `|`) to scripts/ci/check_doc_ids.py, with docstrings naming #574 and the merge driver's rule
- [X] T003 Make `register_rows` and `check_changes` in scripts/ci/check_doc_ids.py read cells through `cells()` (no naive `split("|")` left in the file)
- [X] T004 [P] Unit tests of `cells()` and `unescape()` in scripts/tests/test_check_doc_ids.py: a `|` inside a code span (an extra cell), an escaped `\|` (no extra cell), an empty trailing cell, a line with spaces around the outer pipes

**Checkpoint**: one splitter; `check_doc_ids.py` behaves as before on the repository

---

## Phase 3: User Story 1 – Every register row shows its own status (Priority: P1) 🎯 MVP

**Goal**: the contract never shifts a row (Bug #574)

**Independent Test**: build the contract from a register with a `|` in a code span and an escaped `\|`; status, Source and cites land in the right fields (spec US1 scenarios 1–4)

- [X] T005 [US1] Tests first in scripts/tests/test_factory_dashboard.py: a requirement row with an escaped `\|` in the criterion and title, a row with one cell too many (unescaped `|` in a code span), a change request row with an escaped `\|` in its Change cell and one with an extra cell; assert id, title (unescaped), priority, phase, source, status, cites, and the CR's type, requirements, issue, status; and on core itself (offline) FR-43, FR-46, FR-48 status and source
- [X] T006 [US1] Rewrite `read_requirements` in scripts/factory_dashboard.py on `check_doc_ids.cells` + `unescape`: leading fields from the first cells, Source and Status from the last two, the criterion in between for the cites (data-model.md Register row: leading/trailing fields; research R2); rows with fewer than two cells skipped
- [X] T007 [US1] Rewrite `read_changes` in scripts/factory_dashboard.py the same way (leading six, Issue and Status the last two; cites from every cell but ID and Status)
- [X] T008 [US1] Import `check_doc_ids` in scripts/factory_dashboard.py beside the other CI modules (it is already managed beside `check_roadmap.py` in products) and drop the dashboard's use of `check_roadmap.cells` for the registers (`table_rows` stays for nothing else, or is removed if unused)

**Checkpoint**: core's contract shows FR-43 `deprecated (→ FR-46)` (word in US3), FR-46 `deprecated (→ FR-48)`, FR-48 `implemented`, with whole Sources

---

## Phase 4: User Story 2 – The register is well formed and CI keeps it so (Priority: P1)

**Goal**: the three rows render right on GitHub; `Document IDs` fails a row with the wrong cell count (spec FR-003, FR-004)

**Independent Test**: `Document IDs` fails a fixture register row with 8 cells under a 7-cell header naming `file:line`, the ID and both counts; passes the repository

- [X] T009 [US2] Tests first in scripts/tests/test_check_doc_ids.py: a requirement row with an extra cell fails (`… FR-xx has 8 cells, the header has 7`), one with a missing cell fails, an escaped `\|` passes, an NFR table with its own header, a change request row with an extra cell fails, a change request whose Change cell holds `\|` has its Requirements column read right
- [X] T010 [US2] Add the cell-count rule (data-model.md Register row: validation) to `check_requirements` and `check_changes` in scripts/ci/check_doc_ids.py: track each table's header (the line before the `|---|` separator) and compare every FR/NFR row and CR row with it; update the module docstring
- [X] T011 [US2] Escape the `|` of `<ci|base merge>` as `<ci\|base merge>` in the three cells of FR-43, FR-46 and FR-48 in docs/requirements/requirements.md; no other line changes (`git diff` shows exactly three changed lines)
- [X] T012 [US2] Run `python3 scripts/ci/check_doc_ids.py --base origin/develop` and `python3 scripts/ci/check_consistency.py` (offline where GitHub is unavailable) and confirm both pass on the repository

**Checkpoint**: the register is well formed; CI enforces it

---

## Phase 5: User Story 3 – A one-word status and the relations beside it (Priority: P1)

**Goal**: status words, relations in the contract, the Relations column, the lifecycle filter, the Source search (spec FR-005 – FR-011)

**Independent Test**: on the test document each register page shows single-word statuses, the Relations column with links, and a filter of the words present (spec US3 scenarios 1–8)

### Contract

- [X] T013 [US3] Tests first in scripts/tests/test_factory_dashboard.py: every status form (`implemented`, `accepted`, `proposed`, `verified`, `deprecated (→ FR-NN)`, `deprecated (→ NFR-NN)`, plain `deprecated` with `; withdrawn: …`, an invalid cell kept raw); `replaced_by`; requirement relations with kind order and de-duplication (`replaces` beats `requirement`, `replaced-by` beats both), `#N` issues, items, an unresolved spec-local `FR-009`, no self-relation; ADR relations `supersedes`, `superseded-by`, `refines`, derived `refined-by`; ADR statuses `accepted`, `proposed`, `superseded`; CR relations and statuses `accepted`, `proposed`, `rejected`; the graph node status of a requirement is the word
- [X] T014 [US3] In `read_requirements` (scripts/factory_dashboard.py) set `status` and `replaced_by` from `check_doc_ids.REQ_STATUS` (data-model.md Status word; contract `requirement.status`, `requirement.replaced_by`)
- [X] T015 [US3] Add `link_registers(doc)` in scripts/factory_dashboard.py, run in `build()` before `build_graph`: requirement relations (data-model.md Relation: kinds, rules; research R4), ADR relations (research R5, `check_doc_ids.adr_refs`), CR relations; `read_adrs` keeps the frontmatter's `refines`, `supersedes`, `superseded-by` for it without adding them to the document
- [X] T016 [US3] Extend dashboard/dashboard.schema.json additively (contracts/dashboard-registers.md: `$defs.relation`, `requirement.replaced_by`, `requirement.relations`, `adr.relations`, `changeRequest.relations`); `schema` stays 2
- [X] T017 [US3] Keep the fixture scenario's registers (research R9: a changed register text would move every SHA of the scenario), update the assertions that read the old status text in scripts/tests/test_factory_dashboard.py, and regenerate dashboard/src/test/dashboard.fixture.json with `DASHBOARD_FIXTURE_UPDATE=1`

### Application

- [X] T018 [P] [US3] Add `RelationKind`, `Relation`, `replaced_by`/`relations` fields and `LIFECYCLE` to dashboard/src/domain/dashboard.ts (additive)
- [X] T019 [P] [US3] Add the labels (Relations column, the directional kinds, the search placeholder of Requirements naming Source) to dashboard/src/lib/text/en.ts and pl.ts (additive; the `affects`/`issue` column keys may stay for other users)
- [X] T020 [US3] Pure rules with tests in dashboard/src/features/registers/relations.ts and relations.test.ts: the link target of a relation (graph node, ADR file, issue, none; research R6) and the status filter options in lifecycle order (research R7)
- [X] T021 [US3] In dashboard/src/features/registers/RegisterPages.tsx: the Relations column on Requirements, Decisions and Changes (links per R6, labels for directional kinds, wrapping list), Changes without "Affects" and "Issue", the lifecycle-ordered status filter, and the Requirements search over Source
- [X] T022 [US3] Update dashboard/src/app/App.test.tsx (the register expectations: `deprecated`, a relation link to the graph, Changes' relations) and dashboard/src/features/graph tests only where they read the old fixture status
- [X] T023 [US3] Update dashboard/e2e/registers.spec.ts: FR-91 shows `deprecated` and "replaced by FR-90"; the status filter's options; a relation link opens the graph node; Changes has the Relations column; review R1-2/R1-3: a scenario with every labelled kind (replaces, withdrawn, the four ADR kinds) and the open status filter and the graph reached from a relation end with `checkState`

**Checkpoint**: the three pages show words and relations; the graph agrees

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T024 [P] docs/tech.md: the Dashboard contract paragraph (status word, `replaced_by`, `relations`), the Dashboard application paragraph (Relations column, filter order, Source search) and the `Document IDs` rule (one splitter, cell count), citing FR-33, ADR-0062, ADR-0097, #574
- [ ] T025 Run every check of AGENTS.md that the change touches: `check_doc_ids.py --base origin/develop`, `factory_sync.py --check`, `check_must_coverage.py --list`, `check_sources.py`, `check_env_files.py`, the unittest suites (scripts and generator), `npm --prefix dashboard ci/lint/typecheck/test/build`, `npm --prefix dashboard run e2e` (visual diffs only on the register pages and where FR-91's status shows), the shell tests
- [X] T026 Verify the quickstart (specs/576-register-status-relations/quickstart.md) step by step, including the contract on core itself
- [ ] T027 Visual baselines: confirm the diff is intended, then take them from CI with `npm --prefix dashboard run e2e:accept -- <run id>` after the coordinator pushes (docs/runbooks/visual-baselines.md); until then the e2e visual comparisons of the changed pages are expected to differ

---

## Dependencies & Execution Order

- Phase 1 → Phase 2 → US1 (Phase 3) and US2 (Phase 4) in either order → US3 (Phase 5, needs US1's readers) → Phase 6.
- Within US3: T013 → T014 → T015 → T016 → T017; T018, T019 in parallel; T020 after T018; T021 after T019, T020; T022, T023 after T017 and T021.

## Parallel Example

```text
T004 (splitter tests) beside T003; T018 (domain types) beside T019 (texts); T024 (docs) beside T025's runs.
```

## Implementation Strategy

US1 alone fixes the visible defect (MVP); US2 repairs the source and guards it; US3 is T-89's
presentation. One pull request closes #574 and #576; each phase ends green.
