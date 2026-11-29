---
description: "Task list for F1.7 – migrate accepted design-vault ADRs"
---

# Tasks: Migrate accepted design-vault ADRs to `docs/adr/`

**Input**: Design documents from `specs/015-migrate-vault-adrs/`

**Prerequisites**: plan.md, spec.md, research.md, quickstart.md

**Tests**: no new tests; `scripts/ci/check_doc_ids.py` and quickstart.md cover the
result. Translation fidelity (SC-004) is checked in the pull request review.

**Organization**: grouped by user story. The ADR files were written before plan
(commits d342af9, 63131af); this list records them as done and adds the steps the
first pass skipped.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Setup

- [x] T001 Create issue #15 and branch `chore/15-migrate-vault-adrs` from `develop` with `.specify/extensions/ai-factory/scripts/bash/create-feature-branch.sh`
- [x] T002 Inventory the vault ADRs and record scope, status, mapping and decisions in specs/015-migrate-vault-adrs/research.md (R1–R7)

## Phase 2: User Story 1 – Read a decision in the repository (P1) 🎯 MVP

**Independent test**: quickstart.md commands 2–4.

- [x] T003 [P] [US1] Write docs/adr/ADR-0005-spec-kit-foundation-preset-extension-bundle.md (vault 0002)
- [x] T004 [P] [US1] Write docs/adr/ADR-0006-branching-and-feature-numbering.md (vault 0005)
- [x] T005 [P] [US1] Write docs/adr/ADR-0007-control-plane-documentation-format.md (vault 0006)
- [x] T006 [P] [US1] Write docs/adr/ADR-0008-one-skill-set-for-claude-code-and-copilot.md (vault 0008)
- [x] T007 [P] [US1] Write docs/adr/ADR-0009-ai-attribution-in-commits-and-pull-requests.md (vault 0012)
- [x] T008 [P] [US1] Write docs/adr/ADR-0010-layered-guardrail-enforcement.md (vault 0013)
- [x] T009 [P] [US1] Write docs/adr/ADR-0011-product-profile-ui-and-contract-first.md (vault 0014)
- [x] T010 [P] [US1] Write docs/adr/ADR-0012-two-level-grilling-before-specify.md (vault 0016)
- [x] T011 [P] [US1] Write docs/adr/ADR-0013-managed-and-local-customisation-layers.md (vault 0017)
- [x] T012 [P] [US1] Write docs/adr/ADR-0014-core-installs-its-own-process-from-head.md (vault 0018)
- [x] T013 [P] [US1] Write docs/adr/ADR-0015-ui-skill-set-impeccable-core.md (vault 0019)
- [x] T014 [P] [US1] Write docs/adr/ADR-0016-implementation-standards-know-how-and-small-policies.md (vault 0022)
- [x] T015 [P] [US1] Write docs/adr/ADR-0017-claude-generator-target-domain-rules-and-narrow-always-on.md (vault 0023)

## Phase 3: User Story 2 – Find the repository ADR for a vault ID (P1)

**Independent test**: quickstart.md command 1 and the mapping table.

- [x] T016 [US2] Append index rows ADR-0005 to ADR-0017 and add the vault → repository table (incl. vault:ADR-0021 → ADR-0002, product-scoped note) in docs/adr/README.md

## Phase 4: User Story 3 – Living docs cite repository numbers (P2)

**Independent test**: quickstart.md command 5.

- [x] T017 [P] [US3] Replace vault:ADR-0018 with ADR-0014 in docs/runbooks/self-install-recovery.md
- [x] T018 [P] [US3] Update the rules line and NFR-01 / NFR-02 sources in docs/requirements/requirements.md
- [x] T019 [P] [US3] Add F1.7 to "Done" in docs/roadmap.md

## Phase 5: Polish

- [x] T020 Write spec.md in the Spec Kit template, checklists/requirements.md, plan.md, research.md, quickstart.md (steps skipped in the first pass)
- [x] T021 Run /speckit-analyze and fix findings
- [x] T022 Run quickstart.md and the checks in AGENTS.md

## Dependencies

T002 before T003–T015; T003–T015 before T016–T019; T020–T022 last.
