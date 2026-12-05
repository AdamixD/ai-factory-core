# Implementation Plan: `factory sync` v0 with exported policies (Claude target)

**Branch**: `chore/25-factory-sync-v0` | **Date**: 2026-11-29 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/025-factory-sync-v0/spec.md`

## Summary

Export the four reviewed policies to `policies/<domain>/`, and add a generator
(`generator/factory_sync.py`) that validates policies and skills and writes the
Claude target: `.claude/rules/af-<domain>.md` (ADR-0017), `.claude/skills/af-*`
and `CLAUDE.md`. `--check` replaces `check_skill_copies.py` in CI. Decisions of
this version are recorded in ADR-0020.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: PyYAML 6.0.4 and skills-ref 0.1.1 (Agent Skills reference
validator), declared inline in the script (PEP 723) and resolved by `uv run`

**Storage**: files in the repository

**Testing**: `unittest` (standard library) with fixture repositories written
to temporary directories, run by `uv run` with the same pins

**Target Platform**: macOS and Linux (CI `ubuntu-latest`)

**Project Type**: command-line tool inside core

**Performance Goals**: a full sync of core in under 5 seconds after the first
dependency download

**Constraints**: writes only `CLAUDE.md`, `.claude/rules/af-*`, `.claude/skills/af-*`;
deterministic output (sorted, LF, trailing newline); idempotent

**Scale/Scope**: about 10 policies and 15 skills by the end of F2

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path (ADR-0019); core syncs itself (ADR-0014) |
| II. Specs are history, `docs/` is living state | Pass – `docs/structure.md`, `docs/tech.md` updated in this PR |
| III. Stable identifiers | Pass – rule IDs `GR-<DOM>-NNN` are checked unique; ADR-0020 is the next free number |
| IV. No fork of Spec Kit | Pass – the generator never writes `speckit-*` or `.specify/` |
| V. One source, two agents | Pass – sources stay neutral (skills validated against the Agent Skills standard); a target interface prepares Copilot (F2.5) |
| VI. Guardrails are checks | Known gap, accepted – GR-SEC-001/002 and other `MUST` rules gain checks citing their IDs in part 2 (coverage script); "tracked by hashes" applies to products, the manifest comes with product sync (F2.3, ADR-0020) |
| VII. Decisions are recorded | Pass – ADR-0020 (proposed) |
| VIII. English, attributed, reviewable | Pass |

## Design

### Policy source format (`policies/<domain>/POLICY.md`)

````markdown
---
domain: logging          # equals the directory name
scope: org               # org | type:<type> | stack:<stack>
applies-to: [source]     # list of file classes, or the word always
version: 0.1.0           # semver of the policy
---
# Policy: logging

Optional intro; required for `always` ("Always on: <why>").

### GR-LOG-001
**MUST** – One sentence.            # optional "(scope: type `service`)" after the severity

```text
# Incorrect
...
# Correct
...
```
Rationale: one sentence.
````

Validation (all errors reported together, file and rule named):
- frontmatter has exactly the four keys; `domain` equals the directory; `scope`
  matches the pattern; `applies-to` is `always` or a non-empty list of known
  classes (`source`, `contract`); `version` is semver;
- an `always` policy has an intro paragraph;
- every `### ` heading is `GR-<DOM>-NNN`; one prefix per file; no prefix shared by
  two domains; IDs unique;
- each rule has a severity line `**MUST**` or `**SHOULD**`, one fenced block with
  `# Incorrect` before `# Correct`, and a `Rationale:` line.

### Stack package (`stacks/<stack>/stack.yaml`)

```yaml
schema: 1
file-classes:
  source: ["src/**/*.py"]
  contract: ["contracts/**/*.yaml"]
```

Only a fixture in v0; selected stacks come from `stacks:` in `.factory/factory.yaml`.
An unknown stack in the profile is an error.

### Selection

A policy is selected when its `scope` is `org`, `stack:<s>` with `s` in the
profile, or `type:<t>` with `t` equal to the profile's `type` (absent in core).
Rule-level scope notes are kept as text (spec Assumptions).

### Claude target output

`.claude/rules/af-<domain>.md`:

````markdown
---
paths:
  - "src/**/*.py"
---
# Logging (generated from policies/logging/POLICY.md – do not edit)

- GR-LOG-001 MUST: One sentence.

  ```text
  # Incorrect
  ...
  ```
````

No frontmatter at all for `always`; globs deduplicated, order of first appearance
across stacks in profile order; scope notes kept in the sentence.

`.claude/skills/<name>/`: byte copy of `skills/<name>/` after validation
(`skills_ref.validate`); a skill name must start with `af-`.
`CLAUDE.md`: `@AGENTS.md\n`.

### Code layout

```text
generator/
├── factory_sync.py        CLI + PEP 723 header; `sync` (default) and `--check`
├── factory/
│   ├── __init__.py        build, compare (--check) and sync
│   ├── policies.py        parse and validate POLICY.md
│   ├── profile.py         factory.yaml + stacks/<stack>/stack.yaml
│   ├── skills.py          discover and validate skills
│   └── targets/
│       ├── __init__.py    Target protocol: render(...) -> {path: bytes}, existing(root) -> owned files
│       └── claude.py
└── tests/
    ├── helpers.py         fixture repositories written to temporary directories
    └── test_policies.py  test_sync.py
```

Sync builds the full expected output in memory; `--check` compares it with the tree
(differing, missing, orphaned under owned paths), sync writes it and deletes
orphans. Exit codes: 0 ok, 1 differences or validation errors, 2 usage.

### CI

Job `Generated files` replaces `Skill copies`: `astral-sh/setup-uv` (pinned as in
`speckit-drift`), then `uv run generator/factory_sync.py --check` and
`uv run --with pyyaml==6.0.4 --with skills-ref==0.1.1 python -m unittest discover -s generator/tests`.

## Research

- **PyYAML via PEP 723** – decision in Clarifications; `safe_load` only.
- **skills-ref 0.1.1** (PyPI, repository `anthropics/agentskills`, checked
  2026-11-29): Python API `skills_ref.validate(Path) -> list[str]`; CLI
  `agentskills validate`. `skills/af-merge` passes; Spec Kit skills fail on
  Claude-specific fields, which is why only `skills/` is validated.
- **Rules format** – ADR-0017 and the spike file
  (`spike/14-claude-target:.claude/rules/af-code-comments.md`); the multi-line
  example block replaces the spike's one-line pair because exported examples span
  several lines.

## Project Structure

### Documentation (this feature)

```text
specs/025-factory-sync-v0/
├── spec.md  plan.md  tasks.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
policies/{logging,errors,secrets,git}/POLICY.md, policies/logging/log-entry.schema.json
generator/ (above)
.claude/rules/af-git.md, .claude/rules/af-secrets.md   (generated)
CLAUDE.md                                               (generated)
docs/adr/ADR-0020-*.md, docs/adr/README.md, docs/structure.md, docs/tech.md,
docs/requirements/requirements.md, AGENTS.md, .github/workflows/ci.yml
scripts/ci/check_skill_copies.py                         (removed)
```

**Structure Decision**: a package under `generator/` with one module per concern
and one module per target, so F2.5 adds `targets/copilot.py` only.

## Complexity Tracking

| Item | Why needed | Simpler alternative rejected because |
|---|---|---|
| Two third-party packages | YAML with comments and flow lists; the standard skill format | own parser and own format rules would drift and need their own tests |
