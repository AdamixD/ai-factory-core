---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0016, ADR-0017
---
# ADR-0020 `factory sync` v0 – scope, dependencies and deferred parts

## Context and Problem Statement
ADR-0016 and ADR-0017 define what the generator emits for Claude Code. The roadmap
line F1.5 also asked for a manifest of managed files, a generated `AGENTS.md`,
profile-based selection, validation of skills and policies, a `MUST` coverage script
and a constitution VI amendment. Implementing all of it at once (issue #25) raised
five questions:
- core scripts use only the Python standard library, but the generator reads YAML
  (`.factory/factory.yaml` has inline comments, policies use flow lists);
- the manifest (`.factory/manifest.json`, ADR-0013, ADR-0017) protects local edits
  in products, but v0 syncs only core into itself (ADR-0014);
- the content of core's `AGENTS.md` is specific to core;
- policies name file classes (`applies-to: [source]`), but no stack package exists
  yet to turn them into globs;
- skill sources must stay tool-neutral (ADR-0008), and nothing checks it.

## Decision Drivers
- the shortest path to F1.6, which needs generated rules and skills
- no own code where a standard tool exists
- tool-neutral sources (ADR-0008); Spec Kit files untouched (constitution IV)
- every requirement of ADR-0017 "Confirmation" covered by tests

## Considered Options
1. v0 = policies + Claude target + validation; manifest, generated `AGENTS.md` and
   coverage later; PyYAML and skills-ref through `uv run`
2. Everything of the roadmap line in one change, standard library only
3. Generator only, policies and validation later

## Decision Outcome
Chosen option: "1".

- **Dependencies.** `generator/factory_sync.py` declares PyYAML 6.0.4 and skills-ref
  0.1.1 inline (PEP 723) and runs with `uv run`. uv is already required by Spec Kit
  and set up in CI. Other CI scripts stay standard-library only.
- **Skill validation.** Every `skills/<name>/` must pass the Agent Skills reference
  validator (`skills_ref.validate`): only the standard frontmatter fields, `name`
  equal to the directory. Skill names start with `af-`.
- **Policy validation** is part of the generator (no separate script): frontmatter
  `domain`, `scope` (`org` | `type:<t>` | `stack:<s>`), `applies-to` (`always` or file
  classes `source`, `contract`), `version`; `GR-<DOM>-NNN` rules with one prefix per
  domain, unique IDs, `MUST` / `SHOULD`, an Incorrect / Correct block, a rationale.
- **File classes** expand to globs in the stack package, `stacks/<stack>/stack.yaml`
  (`file-classes`). A product lists its stacks in `.factory/factory.yaml` and repeats
  no globs. The first real stack file comes with F1.6.
- **Ownership without a manifest.** The generator owns `CLAUDE.md`, `.claude/rules/af-*`
  and `.claude/skills/af-*`: it rewrites them, removes orphans and touches nothing
  else. `--check` compares a fresh generation with the tree; CI job `Generated files`
  replaces `scripts/ci/check_skill_copies.py`. The manifest returns with product sync
  (F2.3), where local edits must be detected.
- **`AGENTS.md`** stays hand-written; the generator only keeps `CLAUDE.md` equal to
  `@AGENTS.md`. A generated part common to products comes with product sync (F2.3).
- **Rule-level scope notes** (`(scope: type `service`)`) are copied into the rule
  text; per-rule selection comes with product sync.
- **Part 2 of F1.5** (separate issue): the `MUST` coverage script, checks citing rule
  IDs, a secret scanning check (GR-SEC-001/002) and the constitution VI amendment.

### Consequences
- Good: F1.6 can start as soon as this lands; one entry point validates and generates.
- Good: skills are held to the standard format, which Copilot (F2.5) also reads.
- Good: no own YAML parser and no own skill format rules.
- Bad: the generator needs network on its first run and two pinned third-party
  packages.
- Bad: until part 2, `MUST` rules without a check (GR-SEC-001, GR-SEC-002) are known
  gaps (constitution VI).
- Bad: without a manifest, a hand edit of a generated file in core is overwritten by
  the next sync; CI `Generated files` catches it before merge.

### Confirmation
- `generator/tests/` cover ADR-0017 "Confirmation" and the cases above; CI
  `Generated files` is green on `develop`.
- In core the generator emits exactly `.claude/rules/af-git.md`,
  `.claude/rules/af-secrets.md`, `.claude/skills/af-*` and `CLAUDE.md`.

## Pros and Cons of the Options

### 1. v0 with deferred parts
- Good: small, reviewable, unblocks F1.6.
- Bad: two third-party packages.

### 2. Everything, standard library only
- Good: the roadmap line literally; no dependencies.
- Bad: an own YAML subset parser and own skill rules; red CI until secret scanning
  exists; a manifest that adds nothing in core.

### 3. Generator first
- Good: smallest change.
- Bad: no policies to generate, so the rules target is untested on real content.

## More Information
- Accepted by the maintainer on 2026-11-29 (issue #31) after the implementation
  merged in #26.
- Issue #25, spec `specs/025-factory-sync-v0/`. Decisions taken by the maintainer on
  2026-11-29 before specify and in clarify.
- Refines ADR-0016 ("Generator for two agents") and ADR-0017; does not supersede them.
- skills-ref: https://pypi.org/project/skills-ref/0.1.1/ (repository
  `anthropics/agentskills`), checked 2026-11-29.
