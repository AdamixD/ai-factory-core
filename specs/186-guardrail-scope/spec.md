# Feature Specification: Per-rule scope of guardrail rules in the generator

**Feature Branch**: `feat/186-guardrail-scope`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #186 (type User Story, US-08 of core's roadmap, epic E3 #183, FR-03). Implements
the decision "Per-rule scope" of ADR-0058: a rule's note uses the selector grammar of
`generator/factory/scope.py` (`**MUST** (scope: provides:api) – …`); the generator filters rules
by it in the step shared by all targets, so a product receives only the rules that apply.

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #186)

- Q: Does the generated rule line keep the note `(scope: …)` once rules are filtered by it? →
  A: No. A repository receives only the rules that apply, so the note is dropped from
  `.claude/rules/af-<domain>.md`; it stays in the source and reaches the policies index of US-09.

Settled by ADR-0058 and `policies/README.md` (not asked again): the note narrows the policy's
scope (a rule applies when the policy's `scope:` and the note both select); an invalid note fails
`factory sync`; filtering happens once, before the targets render.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product receives only the rules that apply (Priority: P1)

A product built on a stack without `api` (the React stack) runs `factory sync`.

**Why this priority**: ADR-0058's confirmation; React products today receive GR-ERR-003 and
GR-ERR-004, which only an HTTP API can follow.

**Independent Test**: `generator/tests/test_policies.py` and `generator/tests/test_sync.py`.

**Acceptance Scenarios**:

1. **Given** core's policies and a product profile with `stacks: [react]`, **When** the generator
   builds the output, **Then** `.claude/rules/af-errors.md` holds GR-ERR-001 and GR-ERR-002 and no
   GR-ERR-003 or GR-ERR-004.
2. **Given** a product whose stack provides `api`, **When** it builds, **Then**
   `af-errors.md` holds GR-ERR-001..004 and no line carries `(scope: …)`.
3. **Given** a policy whose every rule is filtered out by its note, **When** it builds, **Then**
   no `af-<domain>.md` is written for it.

### User Story 2 - A broken scope note fails like a broken policy scope (Priority: P1)

A maintainer writes a rule note with an unknown selector or free text.

**Why this priority**: an unparsed note would silently select nothing or everything.

**Independent Test**: `generator/tests/test_policies.py`.

**Acceptance Scenarios**:

1. **Given** `**MUST** (scope: type \`service\`) – …` or `(scope: provides:cli)`, **When**
   `factory sync` runs, **Then** it fails with the rule ID and the selector grammar, and writes
   nothing.

### Edge Cases

- A rule without a note applies wherever its policy applies (unchanged).
- Core (`kind: core`, no stacks) is unchanged: its generated rules have no scoped rule today.
- `scripts/ci/check_must_coverage.py` keeps reading `Rule.scope_note` (owned by another item);
  the field stays.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `generator/factory/policies.py` MUST parse a rule's note with `parse_scope` and keep
  its selectors on the rule; an invalid note MUST be a validation error naming the rule ID.
- **FR-002**: The generator MUST select rules once, before any target renders: a policy reaches a
  target when its `scope:` selects the profile, with only the rules whose note (if any) selects
  the profile; a policy left without rules MUST NOT reach a target.
- **FR-003**: The Claude target MUST render a rule line without the note.
- **FR-004**: `policies/README.md` and `docs/tech.md` MUST describe the filtering as current.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the generator tests pass, among them a React profile on core's policies without
  GR-ERR-003 and GR-ERR-004 (ADR-0058 confirmation).
- **SC-002**: `uv run generator/factory_sync.py --check`, the script tests, `check_doc_ids.py`
  and `check_roadmap.py` pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-06, grilling of #186 | the note in the generated line |
| ADR-0058, ADR-0017, ADR-0047 | `docs/adr/` | per-rule scope, generated rules, `provides:` |
| `policies/README.md` | "Scope: who gets which rule" | the note narrows the policy's scope |
