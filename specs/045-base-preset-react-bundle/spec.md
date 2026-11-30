# Feature Specification: Base preset with the product constitution, a Sources section in specs, and the react bundle

**Feature Branch**: `feat/45-base-preset-react-bundle`

**Created**: 2026-11-30

**Status**: Draft

**Input**: Issue #45, roadmap F1.6 PR 4 of 5: "Spec Kit preset `ai-factory-base` with
the product constitution (including the rule that `contracts/openapi.yaml` is the
only API canon, ADR-0024, NFR-09) and a spec template with a Sources section, plus
the bundle for stack `react` (FR-02). A core ADR for its own scope." Cites FR-02,
FR-11, FR-12, FR-13, NFR-01, NFR-08, NFR-09; ADR-0004, ADR-0005, ADR-0013,
ADR-0014, ADR-0019, ADR-0022, ADR-0023, ADR-0024, ADR-0025, ADR-0026. Adds FR-17
and ADR-0027.

## Clarifications

### Session 2026-11-30 (maintainer, feature grilling before specify)

- Q: How does the product constitution reach `.specify/memory/constitution.md`?
  → A: The preset `ai-factory-base` provides `constitution-template`. `factory
  init` installs the preset after `specify init` and writes the resolved template
  to `.specify/memory/constitution.md` with the product name and the date. The
  file then belongs to the product (kind template, ADR-0022): the product amends
  it with `/speckit-constitution` in a pull request, and core's later changes
  arrive in the preset's template. Not the upstream `constitution-sync` preset and
  not a managed file.
- Q: Does core install `ai-factory-base` itself? → A: Yes (dogfooding, ADR-0005,
  ADR-0014). The Spec Kit lock lists presets as it lists extensions; the drift
  check compares the installed copy with its source and reproduces it in a fresh
  install. Core keeps its own constitution (excluded from drift). Core specs cite
  issues, ADRs and vault reviews in their Sources section.
- Q: Does the `react` stack get its own preset? → A: Yes, a small preset
  `ai-factory-react` that appends a "Stack react" section to the plan template
  (`web/`, Zod schemas in `src/domain`, an MSW handler, end-to-end tests with axe,
  design tokens) and per-story tasks to the tasks template (schema, MSW handler,
  end-to-end test with axe).
- Q: Is the Sources section checked in CI? → A: Yes, by `check_spec_artifacts.py`
  (core and products): the `spec.md` of a spec directory added by the pull request
  has a non-empty `## Sources` section; a line `None – <reason>` is allowed.
  `SRC-NN@vN` citations stay with the `Sources` check (FR-12).
- Q: Which principles does the product constitution have? → A: One
  stack-agnostic constitution: I spec-driven (full path, lean path for `docs/`);
  II specs are history, `docs/` is the living state; III stable identifiers (FR,
  NFR, ADR, SRC, E, US); IV sources are evidence (only `af-intake` writes them,
  citations `SRC-NN@vN`, language exception); V stages and gates (the roadmap
  changes only through `af-roadmap`); VI one API canon `contracts/openapi.yaml`
  (NFR-09); VII core-managed and local layers, `must` guardrails are checks; VIII
  decisions recorded, English, attributed, merged through the merge train. Plus
  Quality Gates and Governance sections.
- Q: Which format does the Sources section have? → A: A table
  `| Source | Reference | Used for |`. Source is `SRC-NN@vN`, an issue `#N`,
  `FR-NN` / `NFR-NN` / `ADR-NNNN`, a roadmap item `E<n>` / `US-NN`, or an external
  URL; Reference is the section, version, commit SHA or date. The check accepts the
  section when it has at least one row that is not a template placeholder, or a
  line `None – <reason>`.
- Q: Which bundles does init install? → A: Bundle `ai-factory` (core extension
  and base preset) in every product and in core; `ai-factory-<stack>` (extension,
  base preset and the stack preset) per selected stack, now `ai-factory-react`.
  Components are added with `--dev` first, then the local bundle is installed with
  `specify bundle install <directory> --offline`, which records the pinned set.
- Q: Which records does the change add? → A: Core ADR-0027 "Base preset, product
  constitution and bundles installed from core" (refines ADR-0005: a local bundle
  carries no payloads, components are added with `--dev`, init writes the
  constitution) and FR-17. FR-02 stays unchanged.

### Session 2026-11-30 (clarify)

No critical ambiguity found in the taxonomy scan (scope, roles, data, flows,
non-functional, integration, edge cases, terminology, completion signals); no
question asked. Two details settled from the spec's own decisions:

- `--skip-speckit` skips everything Spec Kit installs, including presets, bundles
  and the constitution (the template smoke keeps its current behaviour).
- The product constitution starts at version `1.0.0`, ratified and last amended
  on the init date.

### Session 2026-11-30 (implement, maintainer)

- Q: With any preset installed, Spec Kit's template resolution needs Python 3
  with PyYAML (found while verifying the presets; the system `python3` on the
  maintainer's Mac has none, so specify would stop working in core). How is it
  provided? → A: A managed wrapper `scripts/speckit-python` (`uv run --no-project
  --with pyyaml==6.0.4 python3`) and `SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python`
  in the `env` of `.claude/settings.json`, in core and products; other agents and
  terminals export the variable (documented).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A new product starts with its own constitution (Priority: P1)

A product owner creates a product with `factory init`. The product's
`.specify/memory/constitution.md` holds the product constitution with the
product's name, not the upstream placeholder, so every Spec Kit step (plan,
analyze) checks the product's principles from the first feature, including the
rule that `contracts/openapi.yaml` is the only API canon.

**Why this priority**: without it, products run Spec Kit against an empty
placeholder constitution; the constitution is the gate plan and analyze read.

**Independent Test**: run `factory init` for a product without a stack and with
the `react` stack; read the constitution and run the resolver for
`constitution-template` in the product.

**Acceptance Scenarios**:

1. **Given** core at HEAD, **When** `factory init --product formula-maker --ui
   none` runs, **Then** `.specify/memory/constitution.md` names `formula-maker`,
   has principles I–VIII including the API canon (NFR-09), a version and a
   ratification date, and contains no `[PLACEHOLDER]` tokens.
2. **Given** the created product, **When** `specify preset list` runs, **Then**
   `ai-factory-base` is listed, enabled, at the version in core.
3. **Given** a product that amended its constitution, **When** core changes the
   preset's template, **Then** the product's file is not overwritten (the change
   arrives in the template and the product applies it with
   `/speckit-constitution`).

---

### User Story 2 - Every new spec names its sources (Priority: P1)

A developer or agent runs `/speckit-specify` in a product or in core. The spec
starts with a `## Sources` section in which each source the feature relies on is
named with a precise reference (material version and section, issue, requirement,
ADR, roadmap item, external URL with version). A pull request that adds a spec
whose Sources section is missing or still the placeholder fails CI.

**Why this priority**: the Sources section ties specs to versioned evidence
(ADR-0023); without a check it is skipped exactly when it matters.

**Independent Test**: resolve `spec-template` in core and in a fresh product; run
`check_spec_artifacts.py` on branches whose new spec has, lacks, or leaves the
placeholder in the section.

**Acceptance Scenarios**:

1. **Given** core or a product, **When** the spec template is resolved, **Then**
   it contains the upstream sections followed by `## Sources` with the table
   header `| Source | Reference | Used for |` and placeholder guidance.
2. **Given** a pull request that adds `specs/<n>/spec.md` with a filled Sources
   row or `None – <reason>`, **When** `Spec artefacts` runs, **Then** it passes.
3. **Given** a pull request that adds a spec without `## Sources`, with an empty
   section, or with only the template's placeholder row, **When** `Spec artefacts`
   runs, **Then** it fails and names the spec file and the problem.
4. **Given** a pull request that changes no spec directory (lean path) or a spec
   directory that existed before this feature, **When** `Spec artefacts` runs,
   **Then** the Sources rule is not applied.

---

### User Story 3 - A react product gets its stack's Spec Kit layer (Priority: P2)

A product owner creates a product with `--ui web --stack react`. Spec Kit in the
product resolves the plan and tasks templates with a "Stack react" addition, and
the installed bundles are recorded, so plans and task lists of UI features name
the stack's conventions (schemas in `src/domain`, MSW handlers, end-to-end tests
with axe, design tokens) without the agent having to rediscover them.

**Why this priority**: it makes FR-02 true for the first stack and gives every
later stack the same pattern; the product works without it, so P2.

**Independent Test**: run `factory init --ui web --stack react` with Spec Kit;
list presets and bundles and resolve `plan-template` and `tasks-template`.

**Acceptance Scenarios**:

1. **Given** a react product, **When** `specify bundle list` runs, **Then**
   `ai-factory` and `ai-factory-react` are recorded with the versions in core.
2. **Given** a react product, **When** `plan-template` and `tasks-template` are
   resolved, **Then** both contain the react sections after the upstream content.
3. **Given** a product without a stack, **When** the same templates are
   resolved, **Then** they contain no react section and only `ai-factory` is
   recorded.

---

### User Story 4 - Core uses what it ships and detects drift (Priority: P2)

A core maintainer changes the base preset. Core itself installs `ai-factory-base`
and bundle `ai-factory` from HEAD; the Spec Kit drift check fails when the
installed copy differs from `speckit/presets/` or when a fresh install at the pin
does not reproduce the installed files, and tells the maintainer the reinstall
command.

**Why this priority**: keeps core honest (ADR-0014) and protects NFR-01; it does
not change what products receive.

**Independent Test**: edit a preset source without reinstalling and run the
drift check offline; reinstall and run it again.

**Acceptance Scenarios**:

1. **Given** core with the preset installed, **When** a file under
   `speckit/presets/ai-factory-base/` changes without a reinstall, **Then**
   `check_speckit_drift.py --offline` fails, names the file and prints the
   reinstall command.
2. **Given** a reinstalled preset, **When** the drift check runs online,
   **Then** a fresh install of the pin plus the extensions, presets and bundles
   listed in the lock reproduces every installed file (timestamps ignored).
3. **Given** core, **When** a new spec is created, **Then** its spec template has
   the Sources section, while core's own constitution is unchanged.

---

### Edge Cases

- A stack without a preset or bundle directory in core: init installs only the
  base layer for it and does not fail; a stack with a bundle but no preset is
  allowed when the bundle lists only base components.
- `factory init --skip-speckit` (tests, template smoke): no presets, bundles or
  constitution are installed; nothing else changes.
- A product whose constitution was edited: neither init (target must be empty)
  nor a reinstall of the preset overwrites it.
- A spec template change upstream (Spec Kit upgrade): the base preset appends,
  so upstream sections still arrive; the drift check runs against the new pin.
- A Sources section whose table rows are only the placeholder `[Source]` or
  whose only content is an HTML comment: counts as empty.
- `None – <reason>` with an empty reason: counts as empty.
- Core specs that already exist (001–041): never checked for Sources (constitution
  II: history is immutable).
- Two bundles sharing the extension and base preset: Spec Kit records both and
  shares components; removing one keeps the shared components.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST provide a Spec Kit preset `ai-factory-base` that
  contributes `constitution-template` (the product constitution) and appends a
  `## Sources` section to `spec-template`.
- **FR-002**: The product constitution MUST state principles I–VIII as decided
  above, a Quality Gates and a Governance section, a semantic version and a
  ratification date, and contain only the product name and date as values filled
  at init.
- **FR-003**: The constitution MUST state that `contracts/openapi.yaml` is the
  only canonical API description and that a pull request changing an OpenAPI draft
  under `specs/<feature>/contracts/` updates it (NFR-09, ADR-0024).
- **FR-004**: Core MUST provide a preset `ai-factory-react` that appends a "Stack
  react" section to `plan-template` and per-story tasks to `tasks-template`.
- **FR-005**: Core MUST provide a bundle `ai-factory` (core extension and base
  preset) and a bundle `ai-factory-react` (core extension, base preset and react
  preset), each with an exact version per component.
- **FR-006**: `factory init` (without `--skip-speckit`) MUST, after installing Spec
  Kit and the core extension, install the base preset and the base bundle, then for
  each selected stack its preset (if any) and bundle (if any), all from core's
  working tree and offline for the local parts.
- **FR-007**: `factory init` MUST write the base preset's `constitution-template`
  (the only layer that provides it) to `.specify/memory/constitution.md` with the
  product name and the current date filled in.
- **FR-008**: The Spec Kit lock MUST list the presets and bundles core installs
  into itself, like extensions; core MUST have `ai-factory-base` and bundle
  `ai-factory` installed from HEAD.
- **FR-009**: The drift check MUST fail when an installed preset differs from its
  source, when a listed bundle is not recorded at its version, or when a fresh
  install at the pin with the listed extensions, presets and bundles does not
  reproduce the installed files (volatile timestamps ignored); each failure names
  the file and the reinstall command.
- **FR-010**: `check_spec_artifacts.py` MUST fail a pull request that adds a spec
  directory whose `spec.md` lacks a `## Sources` section, or whose section has no
  row other than the template placeholder and no `None – <reason>` line.
- **FR-011**: The Sources rule MUST NOT apply to spec directories that exist on
  the merge base or to lean-path pull requests.
- **FR-012**: `docs/` (tech, structure), the product `AGENTS.md` template, the
  requirements register (FR-17) and the ADR index (ADR-0027, proposed) MUST be
  updated in the same pull request; FR-02 stays unchanged.
- **FR-014**: Core and every product MUST resolve composed templates without a
  manually installed PyYAML: a managed `scripts/speckit-python` and the
  `SPECKIT_PYTHON_EXECUTABLE` setting for Claude Code.
- **FR-013**: CI `Init smoke` MUST assert, in a fresh product, the product
  constitution, the composed spec template with Sources, and the recorded bundle.

### Key Entities

- **Preset**: a directory under `speckit/presets/<id>/` with `preset.yml` and
  templates; installed with `specify preset add --dev`; resolved by priority and
  strategy.
- **Bundle**: a directory under `speckit/bundles/<id>/` with `bundle.yml` and
  `README.md` listing components with exact versions; installing it records them in
  `.specify/bundle-records.json`.
- **Product constitution**: the product's `.specify/memory/constitution.md`,
  written once by init from the base preset, then owned by the product.
- **Sources section**: the `## Sources` table of a spec.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of products created by `factory init` with Spec Kit start with
  a constitution that names the product and contains no placeholder tokens.
- **SC-002**: 100% of specs added after this feature (core and products) carry a
  non-empty Sources section, enforced by CI.
- **SC-003**: A change to a preset source without a reinstall is caught by the
  drift check in 100% of cases (offline mode).
- **SC-004**: A react product resolves the plan and tasks templates with the
  stack section, and a product without a stack resolves them without it, in the
  `Init smoke` run.
- **SC-005**: Creating a product takes no extra manual step compared with today
  (one `factory init` command).

## Assumptions

- Spec Kit stays at 1.4.5 (`6ba8bee`); preset and bundle behaviour was verified in
  a scratch project on 2026-11-30 (preset install does not touch an existing
  constitution; `append` composes; a local bundle records but does not carry
  payloads).
- Preset and bundle versions start at `0.1.0` and require `speckit_version
  >=1.4.5`; the exact pin stays in `.factory/speckit.lock.json`.
- Product sync of presets and bundles (updating them in existing products) is
  F2.3; this feature covers init and core.
- The GitHub Copilot integration (F2.5) will reuse the same presets.

## Sources

| Source | Reference | Used for |
|---|---|---|
| #45 | issue body, 2026-11-30 | scope and grilling decisions |
| ADR-0005 | Decision Outcome (mechanism, distribution in core) | preset, extension and bundle model |
| ADR-0022, ADR-0024 | kinds of files; API canon | constitution as a template file; principle VI |
| NFR-09 | requirements register | API canon rule in the constitution |
| github/spec-kit | v1.4.5, `6ba8beefff8d6408cadd62038e92d459093e33a8`, `docs/presets/overview.md`, `docs/bundles/cli.md` | preset composition, constitution lifecycle, local bundles without payloads |
| Vault roadmap | `01 Plan/M5 Roadmapa i pilotaż.md`, F1.6 line, 2026-11-30 | PR 4 scope |
