# Implementation Plan: Core knowledge skills

**Branch**: `feat/27-knowledge-skills` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/027-knowledge-skills/spec.md` (issue #27, roadmap F1.4, FR-05, FR-06, FR-10)

## Summary

Add four tool-neutral skills to `skills/` and hand-copy them to `.claude/skills/`:

| Skill | Files | Source |
|---|---|---|
| `af-grilling` | `SKILL.md`, `references/product-level.md`, `LICENSE.txt` | adapted from mattpocock/skills `grilling`, `grill-with-docs`, `domain-modeling` |
| `af-requirements` | `SKILL.md` | new; rules of ADR-0007 and ADR-0019 |
| `af-adr` | `SKILL.md`, `assets/adr-template.md`, `LICENSE.txt` | new; the ADR-worthiness test adapted from `domain-modeling` |
| `af-handoff` | `SKILL.md`, `LICENSE.txt` | adapted from mattpocock/skills `handoff` |

Documentation: `docs/structure.md`, `docs/tech.md` and `docs/GLOSSARY.md` name the
skills and the new terms; the process rule in `AGENTS.md` starts with feature
grilling.

## Technical Context

**Language/Version**: Markdown skills (agentskills.io format)

**Primary Dependencies**: `skills-ref` 0.1.1 (`uvx --from skills-ref==0.1.1 agentskills validate`), run locally

**Storage**: N/A

**Testing**: `skills-ref` validation per skill; `check_skill_copies.py`,
`check_doc_ids.py`, `check_spec_artifacts.py`; dry runs of the spec's independent
tests (quickstart)

**Target Platform**: Claude Code now (`.claude/skills/`), GitHub Copilot through the generator (F1.5)

**Project Type**: skills in a process repository

**Performance Goals**: context cost – descriptions ≤ 300 characters, `SKILL.md` < 120 lines (SC-002)

**Constraints**:
- frontmatter only `name`, `description`, `license`, `compatibility`, `metadata`,
  `allowed-tools`; all skills model-invoked;
- tool-neutral wording (ADR-0008): "ask the maintainer" instead of a tool's
  question interface, "load the `af-adr` skill" instead of a tool call;
- `generator/`, `policies/`, `scripts/ci/check_skill_copies.py`, `ci.yml` and the
  Checks section of `AGENTS.md` are not touched (F1.5 runs in parallel);
- `docs/structure.md` is shared with F1.5: one-line change, merged in sequence.

**Scale/Scope**: 4 skills (~8 files), 4 copies, 3 `docs/` files, 1 `AGENTS.md` line

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I Built with itself | full path: specify, clarify, plan, tasks, analyze, implement; branch from the core extension script | pass |
| II `docs/` living state | structure, tech, glossary and `AGENTS.md` updated in this PR | pass |
| III Stable IDs | no new IDs; skills cite FR, NFR and ADR IDs | pass |
| IV No fork | no Spec Kit file touched | pass |
| V One source, two agents | source in `skills/`, copy in `.claude/skills/` by hand until F1.5 | pass |
| VI Guardrails are checks | `Skill copies` in CI; `skills-ref` locally (CI from F1.5); the "status only by the owner" rule stays guidance (`should`) in the skills | pass |
| VII Decisions recorded | decisions of the grilling are feature-scoped (spec Clarifications); none is architecturally significant enough for an ADR | pass |
| VIII English, attributed | English; commits with `#27` and `Co-Authored-By`; MIT notice for adapted skills | pass |

Re-check after design: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/027-knowledge-skills/
├── spec.md
├── plan.md               # this file
├── research.md
├── quickstart.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

`data-model.md` and `contracts/` are not produced: the entities are defined in the
spec and ADR-0007, and the skill format is the agentskills.io specification.

### Source Code (repository root)

```text
skills/af-grilling/{SKILL.md,references/product-level.md,LICENSE.txt}   # new
skills/af-requirements/SKILL.md                                        # new
skills/af-adr/{SKILL.md,assets/adr-template.md,LICENSE.txt}            # new
skills/af-handoff/{SKILL.md,LICENSE.txt}                               # new
.claude/skills/af-{grilling,requirements,adr,handoff}/                 # identical copies
AGENTS.md                      # process rule: feature grilling before specify
docs/structure.md              # skills/ line
docs/tech.md                   # row "Knowledge skills"
docs/GLOSSARY.md               # grounded input, handoff
```

**Structure Decision**: one directory per skill, as `skills/af-merge`; reference
files only where a branch needs them (product level, ADR template).

## Complexity Tracking

No deviations.
