# Feature Specification: Generated policies index `.factory/policies.md` in products

**Feature Branch**: `feat/187-policies-index`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #187 (type User Story, US-09 of core's roadmap, epic E3 #183, FR-03, after US-08
#186). Implements the decision "Policies index in products" of ADR-0058: `factory sync` (and init
until F2.3) writes a generated, managed `.factory/policies.md` – ID, level, sentence, rationale and
the checks that cite the ID – for the rules that apply to the product; the policies' artefacts
(`log-entry.schema.json`) are managed files; `axis-standards.md` reads the index in a tool without
generated rules.

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #187)

- Q: Where do "the checks that cite the ID" come from? → A: From the core layers the product
  receives (the common layer and its stacks): CI steps of their managed workflows and tests of
  their templates, found with the evidence rules of CI `MUST coverage` (ADR-0058 "Coverage
  evidence"), listed at their paths in the product. The index depends on core and the profile
  only, never on the product's own code.
- Q: Does `factory sync` write the index in ai-factory-core too? → A: No, only in products
  (`kind: product`). Core reads `policies/` directly (ADR-0058 "in core from `policies/`") and
  `scripts/ci/check_must_coverage.py --list` gives its checks per layer; an index in core would be
  a second copy of `POLICY.md`.
- Q: Where do the policies' artefacts land in a product? → A: `.factory/policies/<domain>/<file>`,
  only for domains of which the product receives at least one rule; the index links them.

Settled by ADR-0058 and US-08 (not asked again): the index holds only the rules that apply
(`Profile.policies`, per-rule scope); it is tool-neutral and written in the step shared by all
targets; existing products receive it with product sync (F2.3, ADR-0021).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A product carries the full text of its rules (Priority: P1)

A product created by `factory init` (or synced) holds `.factory/policies.md`.

**Why this priority**: ADR-0058's confirmation; products and Copilot need the rationale and the
checks without `policies/` from core.

**Independent Test**: `generator/tests/test_index.py` and `generator/tests/test_sync.py`.

**Acceptance Scenarios**:

1. **Given** core's policies and a product profile, **When** the generator builds the output,
   **Then** `.factory/policies.md` lists every rule that `Profile.policies` selects – ID, level,
   sentence and rationale – and no other rule (a React product: no GR-ERR-003, GR-ERR-004).
2. **Given** a rule that a CI step of a managed workflow or a test of a selected layer's template
   names, **When** it builds, **Then** the rule's entry lists that check by name and product path;
   a rule without such a check says so.
3. **Given** a policy directory with files beside `POLICY.md`, **When** a product receives a rule
   of that policy, **Then** the files are written to `.factory/policies/<domain>/` and the index
   names them; a policy the product receives no rule of writes none.

### User Story 2 - Review reads the index where no rules are generated (Priority: P2)

`af-code-review` runs in a tool without `.claude/rules/` (GitHub Copilot until E6).

**Why this priority**: ADR-0058 "Policies index in products"; today the axis points at
`policies/`, which products do not have.

**Independent Test**: reading `skills/af-code-review/references/axis-standards.md`.

**Acceptance Scenarios**:

1. **Given** a product, **When** the standards axis loads the rules without generated rules,
   **Then** it reads `.factory/policies.md` (core: `policies/<domain>/POLICY.md`).

### Edge Cases

- Core (`kind: core`) receives neither the index nor artefacts; sync in core is unchanged.
- A sync after a stack or the profile changes rewrites the index; an artefact of a policy that no
  longer applies is removed as an orphan.
- Glue files (`stacks/common/glue/`) are not a source of checks here; CI `MUST coverage` does not
  read them either.
- A check whose name cites several IDs is listed under each of them.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The generator MUST render `.factory/policies.md` for a `kind: product` profile from
  the policies and rules that apply (`Profile.policies`), per rule: ID, level, sentence, rationale
  and the checks that cite the ID; marked as generated, never edited by hand. A path-scoped
  policy whose file classes match no file of the product is left out, as the targets leave it out
  (`Profile.paths` empty).
- **FR-002**: A check MUST be found with the same evidence rules as CI `MUST coverage` (one shared
  implementation of the finders): a CI step `name:` in a managed workflow of the common layer or a
  selected stack, or a test name in their templates; listed with its name and its path in the
  product. The index reads the template files init copies (independent of the core checkout's git
  state), while CI `MUST coverage` reads the tracked and new unignored files of its work tree; in
  a clean checkout of core both find the same checks.
- **FR-003**: The files beside a policy's `POLICY.md` MUST be written to
  `.factory/policies/<domain>/` when the product receives a rule of that policy; sync MUST own
  these files and the index (written, compared by `--check`, orphans removed).
- **FR-004**: `axis-standards.md` MUST name `.factory/policies.md` as the rules' source in a
  product without generated rules; `policies/README.md`, `docs/tech.md` and the roadmap MUST
  describe the index as current.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the generator tests pass, among them: `.factory/policies.md` lists every rule that
  applies with its checks (ADR-0058 confirmation), and core's sync writes no index.
- **SC-002**: `uv run generator/factory_sync.py --check`, the script tests (CI `MUST coverage`
  unchanged in result), `check_doc_ids.py` and `check_roadmap.py` pass.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-06, grilling of #187 | checks from core layers, no index in core, artefact path |
| ADR-0058, ADR-0017, ADR-0021, ADR-0047 | `docs/adr/` | the index, generated files, product sync, layers |
| US-08 #186 | `specs/186-guardrail-scope/` | `Profile.policies`, the shared step |
| CI `MUST coverage` | `scripts/ci/check_must_coverage.py` | evidence rules for checks |
