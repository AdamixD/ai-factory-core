# Feature Specification: `factory sync` v0 with exported policies (Claude target)

**Feature Branch**: `chore/25-factory-sync-v0`

**Created**: 2026-11-29

**Status**: Draft

**Input**: Issue #25, roadmap F1.5 part 1 of 2: "Generator `factory sync` v0.
Source (skills, policies) written tool-neutrally (ADR-0008). The generator has a
target architecture and in v0 implements only the Claude target:
`.claude/rules/af-<domain>.md` with `paths`, `applies-to: always` domains without
`paths` (ADR-0017), `.claude/skills/af-*`, always-on through `AGENTS.md` +
`CLAUDE.md` with `@AGENTS.md`. Export the reviewed policy drafts to core."

## Clarifications

### Session 2026-11-29 (maintainer, before specify)

- Q: How many pull requests for F1.5? → A: Two, both on the full path
  (ADR-0019). This feature: policies, their schema check and the generator.
  Part 2 (separate issue): `MUST` coverage, checks citing rule IDs, a secret
  scanning check, constitution VI amendment.
- Q: How does the generator read YAML when core scripts use only the standard
  library? → A: PyYAML declared inline in the script (PEP 723), run with
  `uv run`; uv is already required by Spec Kit and set up in CI. Other CI scripts
  stay standard-library only.
- Q: Does v0 write the manifest `.factory/manifest.json`? → A: No, deferred to
  product sync (F2.3). In v0 the generator owns the `af-` prefix in its output
  directories and `--check` compares a fresh generation with the committed files.
- Q: Does v0 generate `AGENTS.md`? → A: No. `AGENTS.md` stays hand-written until
  product sync (F2.3); the generator only keeps `CLAUDE.md` equal to `@AGENTS.md`.
- Q: Where do file classes (`source`, `contract`) become globs? → A: In the stack
  package, `stacks/<stack>/stack.yaml`, key `file-classes`. v0 has only a test
  fixture; the first real stack file arrives with F1.6.
- All of the above are recorded in ADR-0020 (proposed).

### Session 2026-11-29 (clarify)

- Q: Are skills validated before they are copied? → A: Yes, with the upstream
  Agent Skills reference validator (`skills-ref` 0.1.1, command `agentskills validate`,
  run through `uvx`), not with own format rules. It accepts only the standard
  frontmatter fields, which keeps skill sources tool-neutral (ADR-0008).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A maintainer changes a policy or skill once and the agent files follow (Priority: P1)

A core maintainer edits `policies/<domain>/POLICY.md` or `skills/<name>/` and runs
`factory sync`. The Claude files (`.claude/rules/af-<domain>.md`,
`.claude/skills/af-<name>/`, `CLAUDE.md`) are rewritten from the source; nothing
else in `.claude/` changes.

**Why this priority**: it replaces hand copies (`check_skill_copies.py`) and is the
base for every later target and for product sync.

**Independent Test**: run the generator on a fixture repository and compare the
output with expected files.

**Acceptance Scenarios**:

1. **Given** a policy with `applies-to: [source]` and a stack whose `source` class
   is `src/**/*.py`, **When** sync runs, **Then** `.claude/rules/af-<domain>.md`
   has frontmatter with exactly `paths: ["src/**/*.py"]` and a body with every
   rule sentence and its Incorrect / Correct pair, without rationale.
2. **Given** a policy with `applies-to: always`, **When** sync runs, **Then** its
   rules file has no `paths`.
3. **Given** a policy whose file classes expand to no globs for the selected stacks
   (core: `stacks: []`), **When** sync runs, **Then** no rules file is written for it.
4. **Given** a skill `skills/af-merge/`, **When** sync runs, **Then**
   `.claude/skills/af-merge/` is a byte-identical copy and `.claude/skills/speckit-*`
   is untouched.
5. **Given** a stale `.claude/rules/af-old.md` or `.claude/skills/af-old/` with no
   source, **When** sync runs, **Then** it is removed.
6. **Given** any state, **When** sync runs, **Then** `CLAUDE.md` is exactly
   `@AGENTS.md` and a newline.

---

### User Story 2 - CI fails when generated files drift from the source (Priority: P1)

A contributor edits `.claude/rules/af-secrets.md` by hand or forgets to run sync
after changing a skill. CI fails and names the file and the command to run.

**Independent Test**: `--check` on a fixture with one edited generated file exits
non-zero and names the file.

**Acceptance Scenarios**:

1. **Given** committed output equal to a fresh generation, **When** `--check` runs,
   **Then** it passes and writes nothing.
2. **Given** one generated file edited, missing or orphaned, **When** `--check`
   runs, **Then** it fails and lists every differing path.

---

### User Story 3 - Policies are valid before they are generated (Priority: P2)

A maintainer adds a rule with a duplicate ID or without an example pair. CI fails
the policy check and names the file and rule.

**Independent Test**: the check on fixture policies with known defects reports each
defect.

**Acceptance Scenarios**:

1. **Given** the four exported policies, **When** the check runs, **Then** it passes.
2. **Given** a duplicate `GR-…` ID, a heading that does not match the domain
   prefix, a severity other than `MUST` / `SHOULD`, a missing Incorrect / Correct
   pair, or missing / unknown frontmatter fields, **When** the check runs, **Then**
   it fails and names each defect.

### Edge Cases

- A policy lists an unknown file class → the check fails (not silently skipped).
- `applies-to` is neither `always` nor a non-empty list → the check fails.
- A skill directory without `SKILL.md`, or with frontmatter fields outside the Agent
  Skills standard (for example `user-invocable`) → sync fails and names it.
- Globs from several stacks are merged and deduplicated in a stable order.
- Running sync twice produces no change (idempotent).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST contain `policies/<domain>/POLICY.md` for `logging`,
  `errors`, `secrets` and `git`, exported from the reviewed drafts, with
  frontmatter `domain`, `scope`, `applies-to`, `version`, and
  `policies/logging/log-entry.schema.json`.
- **FR-002**: GR-GIT-001 MUST state the commit subject format of NFR-07
  (`<type>[(scope)][!]: #<issue> <description>`), replacing the draft's
  `(#<issue>)` suffix form.
- **FR-003**: A CI check MUST validate every policy: frontmatter fields and values,
  `### GR-<DOM>-NNN` headings with the domain's prefix, IDs unique across all
  policies, severity `MUST` or `SHOULD`, an Incorrect / Correct pair per rule,
  and file classes known to the schema (`source`, `contract`).
- **FR-004**: `factory sync` MUST emit, per selected policy, one
  `.claude/rules/af-<domain>.md` with `paths` (a YAML list) if and only if
  `applies-to` is not `always` (ADR-0017), a "generated – do not edit" header,
  and each rule as `GR-… MUST|SHOULD: sentence` with its example pair; no rationale.
- **FR-005**: File classes MUST expand to globs from `stacks/<stack>/stack.yaml`
  (`file-classes`) for the stacks in `.factory/factory.yaml`; a domain with no
  globs MUST NOT be emitted.
- **FR-006**: `factory sync` MUST copy every `skills/<name>/` to
  `.claude/skills/<name>/` (names prefixed `af-`) and MUST NOT write or delete
  anything outside `.claude/rules/af-*`, `.claude/skills/af-*` and `CLAUDE.md`.
- **FR-007**: `factory sync` MUST remove `af-*` rules and skills without a source.
- **FR-008**: `factory sync --check` MUST exit non-zero and list each differing,
  missing or orphaned path without writing; CI MUST run it in place of
  `check_skill_copies.py`, which is removed.
- **FR-009**: The generator MUST keep target-specific code behind one target
  interface so that the Copilot target (F2.5) adds a target without changing
  policy or skill parsing.
- **FR-010**: Sync and its check MUST fail when a skill source does not pass the
  Agent Skills reference validator, naming the skill and the validator's message.
- **FR-011**: `docs/structure.md`, `docs/tech.md`, `AGENTS.md` (Checks) and the
  requirements register (FR-03 status, new rows if needed) MUST be updated;
  ADR-0020 (proposed) records the v0 decisions.

### Key Entities

- **Policy**: one domain; frontmatter + rules `GR-<DOM>-NNN` (severity, sentence,
  example pair, rationale).
- **File class**: a named set of files (`source`, `contract`) that a stack expands
  into globs.
- **Stack package**: `stacks/<stack>/stack.yaml` with `file-classes`.
- **Target**: an agent format (Claude in v0) that maps policies and skills to files.

## Success Criteria *(mandatory)*

- **SC-001**: In core, sync produces exactly `af-git.md` and `af-secrets.md` in
  `.claude/rules/`, `af-merge` in `.claude/skills/`, and leaves every other file
  unchanged.
- **SC-002**: The generator tests cover every acceptance scenario of US1–US3 and
  pass in CI; `--check` passes on this pull request.
- **SC-003**: Running sync on a clean tree twice leaves `git status` empty.

## Assumptions

- Rule-level scope annotations (`(scope: type service)`) are copied as text in v0;
  selection by product type comes with product sync, since core has no type
  `service` and syncs only itself.
- Policies in core apply only through stacks or `always`; core's own Python
  scripts are not a stack.
- The `--check` output is committed by the contributor (`uv run generator/factory_sync.py`).
- Part 2 adds the coverage script; until then `MUST` rules without a check in core
  (GR-SEC-001/002) are known gaps listed in that issue.
