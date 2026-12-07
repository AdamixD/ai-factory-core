# Feature Specification: Stacks as building blocks

**Feature Branch**: `feat/193-stacks-building-blocks`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #193 (type User Story, US-02 of core's roadmap, epic E3 #183). Implements
ADR-0047 (accepted 2026-12-04) in the generator: the product profile follows from `stacks:`,
a stack package declares what it provides (`provides:`), packages never name each other,
and the glue between packages lives in the common layer. ADR-0048 (one backend package,
`fastapi` first) and ADR-0037 (file class `ui`) are already decided. FR-11 and FR-13 are
replaced by FR-35 and FR-36.

## Clarifications

### Session 2026-12-06 (maintainer, feature grilling of #193)

- Q: How does a product (CI `Roadmap`, the router) know the capabilities of its stacks, when
  it has no `stacks/*/stack.yaml`? → A: `factory sync` generates `.factory/capabilities.json`
  (like `.factory/file-classes.json`): what each selected stack provides and their union.
  The roadmap check picks the stages by capability `ui`; when the file is missing it keeps
  today's default (the full list, with the prototype stages).
- Q: How are the UI skills (`af-ui`, `af-prototype`, today `stack:react`) selected? → A: a new
  scope selector `provides:<capability>`; both skills move to `provides:ui`, so a new UI stack
  gets them without a change to the skills.
- Q: What happens to `ui:` in existing profiles ("they lose the field at their next sync")?
  → A: `factory sync` removes the `ui:` line from `.factory/factory.yaml`, keeping the other
  lines and comments; `factory sync --check` reports the profile as a difference; init no
  longer writes it.
- Q: Where does the backend stack contract (ADR-0047 rule 6) live in core? → A: a new
  `stacks/README.md` holds the contract of every stack package (`stack.yaml`, `provides:`,
  isolation) and the backend contract; the generator enforces what is mechanical
  (`provides: [api]` needs `directory: api`, two `api` packages are refused).
- Q: FR-11 and FR-13 are `proposed`, so no change request applies; may they be deprecated in
  favour of new rows? → A: Yes: FR-11 → `deprecated (→ FR-35)`, FR-13 →
  `deprecated (→ FR-36)` (maintainer's instruction, 2026-12-06).
- Q (from the roadmap, no question needed): which glue content ships now? → A: US-02 ships the
  mechanism (glue switched on by capabilities, filled from what packages declare); the
  concrete glue for `[react, fastapi]` (dev proxy, `compose`, shared CI job) is US-05's scope
  (`docs/roadmap.md`, US-05), tested here with fixture packages.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Init without `--ui`: the shape follows from the stacks (Priority: P1)

A developer creates a product with `factory init --product <name> --stack <s>...` and no
`--ui`. The product's profile lists its stacks and nothing else about its shape; the stages
of its roadmap, its file classes and its skills follow from what the stacks provide.

**Why this priority**: it removes the duplicated field (ADR-0047 rule 1), which every other
story builds on.

**Independent Test**: run init with `--stack react`, with a backend fixture package and with
both; check the profile, `.factory/capabilities.json`, the file classes and the selected
skills, and that CI `Roadmap` accepts the matching stage list.

**Acceptance Scenarios**:

1. **Given** core, **When** init runs with `--stack react` and no `--ui`, **Then** the product
   is created, its profile has no `ui` line and `.factory/capabilities.json` lists `ui` for
   `react`.
2. **Given** core with a package providing `api`, **When** init runs with only that package,
   **Then** the product gets no UI skills and the stage list without the prototype stages
   (P0a, P0b, P3, P4, P5).
3. **Given** a product providing `ui`, **When** CI `Roadmap` runs, **Then** it expects the
   stages P0a, P0b, P1, P2, P3, P4, P5.
4. **Given** init called with `--ui`, **When** it runs, **Then** it stops with a message that
   the flag is gone and the shape follows from `--stack` (ADR-0047).

---

### User Story 2 - A stack package declares what it provides (Priority: P1)

A maintainer of core writes a stack package with `provides:` in its `stack.yaml` instead of
`ui: true`; the generator validates it and refuses contradictions.

**Why this priority**: capabilities are the input of every rule in ADR-0047.

**Independent Test**: generator tests with fixture packages.

**Acceptance Scenarios**:

1. **Given** a package with file class `ui` or a `catalogue:` and without `provides: [ui]`,
   **When** init or sync loads it, **Then** it is refused, naming the package.
2. **Given** a package with the old key `ui: true`, **When** it is loaded, **Then** it is
   refused with the message that `provides: [ui]` replaces it.
3. **Given** two packages that provide `api`, **When** init runs with both, **Then** it refuses
   with "two packages provide `api`" naming both, and writes nothing.
4. **Given** a package that provides `api` with a directory other than `api`, **When** it is
   loaded, **Then** it is refused.
5. **Given** an unknown capability, **When** a package declares it, **Then** it is refused,
   listing the known ones.

---

### User Story 3 - Packages never name each other; glue lives in the common layer (Priority: P2)

A core maintainer adds a package without touching another one. A check fails when a file of a
package names another package. Glue between packages is declared in the common layer and
switched on by capabilities, filled from what the packages declare (for example a dev port).

**Why this priority**: it keeps packages interchangeable (ADR-0047 rules 2–4); the concrete glue
comes with US-05.

**Independent Test**: generator tests: a fixture package naming another fails the check; a
fixture glue entry for `[ui, api]` is written only when both are provided, with the declared
values filled in.

**Acceptance Scenarios**:

1. **Given** a file under `stacks/<a>/` that contains the name of package `b` as a word,
   **When** `factory sync --check` runs in core, **Then** it fails naming the file and `b`.
2. **Given** a glue entry in `stacks/common/stack.yaml` that needs `ui` and `api`, **When** init
   creates a product providing both, **Then** its files are written with the values the
   packages declare; **When** the product provides only one, **Then** nothing of it is written.
3. **Given** a glue file using a value no selected package declares, **When** init runs,
   **Then** it refuses, naming the value.

---

### User Story 4 - Existing profiles and readers migrate (Priority: P2)

Core's own profile, the pilot `formula-maker` fixtures and every reader of `ui` move to the new
model; existing products lose the field at their next sync.

**Why this priority**: the old field must not stay as a second source of truth.

**Independent Test**: `git grep` finds no reader of the profile's `ui`; `factory sync` on a
fixture product with `ui: web` removes the line and keeps the comments.

**Acceptance Scenarios**:

1. **Given** a product profile with `ui: web` and a comment on the next line, **When**
   `factory sync` runs, **Then** the `ui` line is gone and every other line is unchanged;
   `--check` before that reported `.factory/factory.yaml` as a difference.
2. **Given** core, **When** the checks of `AGENTS.md` run, **Then** they pass with core's
   profile without `ui`.
3. **Given** the router (`scripts/factory_status.py`), **When** it reports the profile, **Then**
   it reports `provides` instead of `ui`, and the stage list follows from it.

### Edge Cases

- A product with no stacks (`stacks: []`) provides nothing: no UI skills, stages without the
  prototype.
- A profile that still has `ui:` while the capabilities file is missing (a product before its
  next sync): the roadmap check keeps today's default, the full stage list.
- `common` listed in `stacks:` stays refused; the common layer declares no `provides:`.
- Core (`kind: core`) keeps its own stages (KM2…KM5, ADR-0044) whatever it provides.
- A package's own name and the word `common` are not "another package" for the isolation check.
- A `provides:` that is not a list, or lists a capability twice, is refused.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Init MUST NOT accept or write a `ui` value; the profile template has no `ui`
  line, and `--ui` stops with exit 64 and a message pointing to `--stack` (FR-35, ADR-0047
  rule 1).
- **FR-002**: `stack.yaml` MUST declare its capabilities as `provides:`, a list drawn from
  `ui` and `api`; `ui: true` is refused with a message naming `provides: [ui]`; `react`
  declares `provides: [ui]` (FR-36, ADR-0047 rule 2).
- **FR-003**: File class `ui` and `catalogue:` MUST need `provides: [ui]` (ADR-0037, ADR-0047
  rule 2).
- **FR-004**: A package that provides `api` MUST use `directory: api`, and init and sync MUST
  refuse two packages providing `api` in one product with the message "two packages provide
  `api`" (ADR-0047 rule 5).
- **FR-005**: `factory sync` MUST generate `.factory/capabilities.json` with each selected
  stack's capabilities and their union, and report it as a difference when it is stale.
- **FR-006**: Skill and policy scopes MUST accept the selector `provides:<capability>`;
  `af-ui` and `af-prototype` MUST use `provides:ui`.
- **FR-007**: CI `Roadmap` and the router MUST pick a product's stages by capability: `ui`
  gives P0a, P0b, P1, P2, P3, P4, P5; without `ui`, P0a, P0b, P3, P4, P5; core keeps
  KM2…KM5; the router reports `profile.provides` instead of `profile.ui`.
- **FR-008**: `factory sync` MUST remove a `ui:` line from `.factory/factory.yaml`, keeping
  the other lines byte for byte, and `--check` MUST report it as a difference.
- **FR-009**: `factory sync --check` in core MUST fail when a file under `stacks/<a>/` names
  another stack package `b` as a word.
- **FR-010**: The common layer MUST support glue entries that need a set of capabilities; init
  writes their files only when the product provides all of them, and fills placeholders of
  the form `{{<capability>.<key>}}` from the providing package (`directory`, and
  `dev-port` when declared); an unknown placeholder is refused.
- **FR-011**: `stacks/README.md` MUST describe the stack package contract and the backend
  contract of ADR-0047 rule 6.
- **FR-012**: Core's profile, the `formula-maker` and `pricing-service` eval fixtures, the
  skills `af-roadmap` and `af-derive-model`, the `af-factory`, `af-code-review`, `af-intake`
  and `af-ui` eval setups, `docs/tech.md`, `AGENTS.md`, CI `Init smoke` and `Template smoke`
  MUST stop using `ui` of the profile and `--ui`.
- **FR-013**: FR-35 and FR-36 MUST be added to the register (`proposed`); FR-11 and FR-13 become
  `deprecated (→ FR-35)` and `deprecated (→ FR-36)`; citations of FR-11 and FR-13 in the
  generator, CI, `docs/` and the roadmap move to the new IDs (the comment in
  `stacks/react/template/playwright.rules.test.ts` keeps FR-13: a deprecated ID stays
  resolvable, and the template is outside this change).

### Key Entities

- **Capability**: what a stack package gives a product: `ui` (a user interface: prototype
  stages, UI skills, file class `ui`) or `api` (a backend; at most one per product).
- **Stack package**: `stacks/<name>/` with `stack.yaml` declaring `provides:`, its directory,
  file classes, managed files and smoke.
- **Glue entry**: part of the common layer that needs a set of capabilities and is filled
  from the providing packages' declarations.
- **Capabilities file**: `.factory/capabilities.json`, generated by sync, read by CI `Roadmap`
  and the router.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every check of `AGENTS.md` and every CI job passes on the branch.
- **SC-002**: Init succeeds without `--ui` for `[react]`, for a backend fixture and for both;
  their stages, file classes and skills follow from `provides:` (generator tests).
- **SC-003**: `git grep` finds no reader of the profile's `ui` and no `--ui` outside ADRs,
  old specs and the changelog.
- **SC-004**: Each refusal of ADR-0047's Confirmation (file class `ui` without `provides: [ui]`,
  two `api` packages, a package naming another) has a test that fails without the rule.

## Assumptions

- No `fastapi` or `node` package exists yet (US-04); backends are fixture packages in tests,
  and the template smoke matrix stays `[react]` until US-04 adds `[fastapi]` and
  `[react, fastapi]` (ADR-0047 rule 8).
- The product repository `ai-factory-formula-maker` is not changed; it loses `ui:` at its next
  sync (US-13).
- Adding a stack to an existing product is US-03.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #193 | issue body, 2026-12-05 | scope and acceptance |
| ADR-0047 | accepted 2026-12-04 | capabilities, composition rules, backend contract, migration |
| ADR-0048 | accepted | one backend package, `fastapi` first |
| ADR-0037 | accepted | file class `ui` |
| ADR-0044 | accepted | core's own stages |
| FR-11, FR-13 | register on `develop` @ 1f8c366 | replaced by FR-35, FR-36 |
| US-05 | `docs/roadmap.md` @ 1f8c366 | concrete glue for `[react, fastapi]` is out of scope |
