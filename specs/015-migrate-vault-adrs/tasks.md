---
description: "Task list for F1.7 – migrate accepted design-vault ADRs"
---

# Tasks: Migrate accepted design-vault ADRs to `docs/adr/`

**Input**: `specs/015-migrate-vault-adrs/spec.md`

**Tests**: none new; `scripts/ci/check_doc_ids.py` covers numbers and the index.

**Plan**: documentation only, no code; plan.md is not needed (constitution
"Quality Gates" apply through the checks in `AGENTS.md`).

- [x] T001 Create issue #15 and branch `chore/15-migrate-vault-adrs` (core extension script)
- [x] T002 List accepted vault ADRs with scope `core` or `wszystkie`; record decisions (spec.md, Clarifications)
- [x] T003 Write docs/adr/ADR-0005 … ADR-0017 in English
- [x] T004 Append index rows and the vault → repository table to docs/adr/README.md
- [x] T005 Update vault references in docs/runbooks/self-install-recovery.md, docs/requirements/requirements.md, docs/roadmap.md
- [x] T006 Run the checks from AGENTS.md
