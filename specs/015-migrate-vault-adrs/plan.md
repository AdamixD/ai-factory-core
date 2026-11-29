# Implementation Plan: Migrate accepted design-vault ADRs to `docs/adr/`

**Branch**: `chore/15-migrate-vault-adrs` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/015-migrate-vault-adrs/spec.md` (issue #15, roadmap F1.7)

## Summary

Write one English MADR 4.0 file per accepted in-scope vault ADR (13 files,
ADR-0005 to ADR-0017), adapted to the form of ADR-0002 to ADR-0004: decision
tables, short sections, repository cross-references, provenance in "More
Information". Extend the ADR index with the new rows and a vault → repository
table, and replace migrated vault IDs in `docs/` outside `docs/adr/`. No code.

## Technical Context

**Language/Version**: Markdown (MADR 4.0 with YAML frontmatter)

**Primary Dependencies**: none; source is the design vault `AI-Factory/02 ADR/` (Polish)

**Storage**: files in `docs/adr/`

**Testing**: `scripts/ci/check_doc_ids.py` (ADR numbers, index, statuses) and the
other checks in `AGENTS.md`; review by the maintainer for translation fidelity

**Target Platform**: GitHub repository (rendered Markdown)

**Project Type**: documentation change in a process repository

**Performance Goals**: N/A

**Constraints**: ADR-0001 to ADR-0004 are not edited (constitution VII); index
rows appended at the end (ADR-0003); English only (constitution VIII)

**Scale/Scope**: 13 ADRs (about 7,000 words of source), 4 `docs/` files

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I Built with itself | branch from the core extension script (ADR-0004); spec, plan and tasks through Spec Kit | pass (see Complexity Tracking: first commit skipped steps) |
| II `docs/` living state | ADR index, runbook, requirements register, roadmap updated in this PR | pass |
| III Stable IDs | new numbers ADR-0005 to ADR-0017, next free on `develop` 854702a; vault IDs prefixed `vault:` | pass |
| IV No fork | no Spec Kit file touched | pass |
| V One source, two agents | not affected | n/a |
| VI Guardrails are checks | not affected; `check_doc_ids.py` validates the index | pass |
| VII Decisions recorded | each decision was accepted by the owner in the vault, and the owner set `accepted` for the migrated files in this session (only the owner changes a status; precedent ADR-0002); no decision is rewritten | pass |
| VIII English, attributed | English; commits with `#15` and `Co-Authored-By` | pass |

Re-check after design: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/015-migrate-vault-adrs/
├── spec.md
├── plan.md               # this file
├── research.md           # inventory, mapping, translation decisions
├── quickstart.md         # how to validate the result
├── checklists/
│   └── requirements.md
└── tasks.md
```

`data-model.md` and `contracts/` are not produced: the only entities (vault ADR,
repository ADR, mapping) are defined in the spec, and the change exposes no
interface.

### Source Code (repository root)

```text
docs/
├── adr/
│   ├── ADR-0005-… to ADR-0017-…   # new
│   └── README.md                   # mapping table + index rows
├── requirements/requirements.md    # rules line, NFR-01/02 sources
├── roadmap.md                      # F1.7 done
└── runbooks/self-install-recovery.md
```

**Structure Decision**: one file per decision, `ADR-NNNN-kebab-title.md` (ADR-0007).

## Complexity Tracking

| Deviation | Why needed | Simpler alternative rejected because |
|---|---|---|
| Migrated ADRs are `accepted` on arrival | the owner accepted each decision in the vault and set the status for the migration in this session (constitution VII allows only the owner to change a status) | `proposed` until re-accepted would leave ADR-0001's one-line summaries as the only binding text and block F1.5 on a formality |
| The first commit (d342af9) wrote a shortened spec and tasks by hand and skipped plan and analyze | none – a process slip by the agent | corrected in this revision at the maintainer's request; whether `chore`/`docs` branches may use a lean path is left to the router decision in F1.4 |
