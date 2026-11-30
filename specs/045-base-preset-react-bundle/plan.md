# Implementation Plan: Base preset with the product constitution, a Sources section in specs, and the react bundle

**Branch**: `feat/45-base-preset-react-bundle` | **Date**: 2026-11-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/045-base-preset-react-bundle/spec.md`

## Summary

Add two Spec Kit presets (`ai-factory-base`: product constitution template and a
`## Sources` section appended to the spec template; `ai-factory-react`: stack
sections appended to the plan and tasks templates) and two local bundles
(`ai-factory`, `ai-factory-react`) under `speckit/`. `factory init` installs them
at core's pin after the extension, writes the product constitution and records the
product's lock. Core installs `ai-factory-base` and bundle `ai-factory` itself; the
lock and the drift check cover presets and bundles. `check_spec_artifacts.py`
requires a non-empty Sources section in a new spec. Record ADR-0027 and FR-17.

## Technical Context

**Language/Version**: Python 3.11+ (generator, checks; checks standard library
only); Markdown and YAML for presets and bundles

**Primary Dependencies**: Spec Kit 1.4.5 at `6ba8bee` through `uvx` (unchanged
pin); PyYAML 6.0.4 (generator, unchanged)

**Storage**: files in the repository (`speckit/`, `.specify/`, `.factory/`)

**Testing**: `unittest` – `generator/tests/test_init.py` (fake runner: command
sequence, constitution, product lock); the shell test
`scripts/tests/test_check_spec_artifacts.sh` (Sources rule); a new
`scripts/tests/test_check_speckit_drift.py` for the preset and bundle steps; CI
`Init smoke` with Spec Kit for `--ui none` and for `--ui web --stack react`;
template smoke because `stacks/common/template/AGENTS.md` changes

**Target Platform**: macOS and Linux (CI `ubuntu-latest`)

**Project Type**: command-line tools, Spec Kit presets and bundles

**Performance Goals**: init adds at most three `uvx` calls per layer (cached
after the first); no measurable change to the checks

**Constraints**: no fork and no edit of upstream-installed files (constitution
IV); presets `append` only; offline install of local parts; versions `0.1.0`,
`requires.speckit_version: ">=1.4.5"`

**Scale/Scope**: 2 presets, 2 bundles, 3 changed scripts (init, drift, spec
artefacts), CI, docs, 1 ADR, 1 FR

## Constitution Check

| Principle | Status |
|---|---|
| I. Spec-driven, built with itself | Pass – full path; core installs the base preset and bundle from HEAD |
| II. Specs are history, `docs/` is living state | Pass – `docs/tech.md`, `docs/structure.md`, GLOSSARY, register, ADR index, product `AGENTS.md` template in this PR; old specs are not checked for Sources |
| III. Stable identifiers | Pass – FR-17 and ADR-0027 appended with the next free IDs |
| IV. No fork of Spec Kit | Pass – only supported primitives (preset, bundle); installed files come from `specify` commands, never hand edits; drift check extended |
| V. One source, two agents | Pass – presets are agent-neutral templates; Copilot reuses them (F2.5) |
| VI. Guardrails are checks | Pass – the Sources rule is a CI check; the API canon principle is backed by `Contract` (NFR-09) |
| VII. Decisions are recorded | Pass – ADR-0027 (proposed) |
| VIII. English, attributed, reviewable | Pass |

## Design

### 1. Layout (spec FR-001, FR-004, FR-005)

```text
speckit/
├── extensions/ai-factory/            unchanged
├── presets/
│   ├── ai-factory-base/
│   │   ├── preset.yml                id ai-factory-base, 0.1.0; constitution-template (replace),
│   │   │                             spec-template (append)
│   │   ├── README.md
│   │   └── templates/
│   │       ├── constitution-template.md   product constitution with [PROJECT_NAME],
│   │       │                              [RATIFICATION_DATE], [LAST_AMENDED_DATE]
│   │       └── spec-sources.md            "## Sources" section with the table
│   └── ai-factory-react/
│       ├── preset.yml                id ai-factory-react, 0.1.0; plan-template, tasks-template (append)
│       ├── README.md
│       └── templates/
│           ├── plan-react.md         "## Stack react (`web/`)" checks for the plan
│           └── tasks-react.md        per-story tasks for the stack
└── bundles/
    ├── ai-factory/{bundle.yml, README.md}         extension ai-factory 0.1.0, preset ai-factory-base 0.1.0
    └── ai-factory-react/{bundle.yml, README.md}   + preset ai-factory-react 0.1.0
```

- Stack link by name, no change to the stack package contract (ADR-0024): stack
  `<s>` uses `speckit/presets/ai-factory-<s>/` and `speckit/bundles/ai-factory-<s>/`
  when they exist. A test in `generator/tests/test_init.py` keeps every bundle's
  component versions equal to the component sources' versions.
- Preset priority: base `10`, stack `5` (a stack can override the base; today they
  touch different templates). Bundles declare the same priority and strategy as
  the install commands (Spec Kit compares them).

### 2. Product constitution (spec FR-002, FR-003, US1)

`templates/constitution-template.md`, title `# [PROJECT_NAME] Constitution`,
upstream placeholder names so `/speckit-constitution` recognises them:

- I. Spec-Driven: every change through specify → clarify → plan → tasks →
  analyze → implement; a pull request changing only `docs/` takes the lean path
  (CI `Spec artefacts`); every new spec names its sources.
- II. Specs Are History, `docs/` Is the Living State.
- III. Stable Identifiers: FR, NFR, ADR, SRC, E, US never reused; changed →
  new row, old `deprecated (→ ID)`.
- IV. Sources Are Evidence: only `af-intake` writes `docs/sources/`; originals
  byte for byte, never translated; artefacts cite `SRC-NN@vN §<section>`; CI
  `Sources`.
- V. Stages and Gates: the roadmap (`docs/roadmap.md`) names the stage and gate
  and changes only through `af-roadmap`; a new requirement gets a roadmap item
  (CI `Roadmap`).
- VI. One API Canon: `contracts/openapi.yaml` is the only canonical API
  description; feature drafts live in `specs/<feature>/contracts/` and the pull
  request that changes one updates the canon; no OpenAPI document elsewhere; no
  remote `$ref` (CI `Contract`, NFR-09 of ai-factory-core).
- VII. Core-Managed and Local Layers: generated and managed files change only
  through core; product customisation in `.factory/local/`; a `must` guardrail
  is a CI check.
- VIII. Decisions Recorded, English, Attributed, Reviewable: ADRs (`af-adr`,
  `proposed` until the owner decides); English except `docs/sources/**`;
  Conventional Commits with the issue; `Co-Authored-By`; merge train only.
- Quality Gates: product CI green, including each stack's workflow (for `react`:
  lint with boundaries, tokens and licences, typecheck, tests, build, end-to-end
  with axe); `docs/` updated.
- Governance: amendments by pull request with `/speckit-constitution`, an ADR
  when significant, semantic version; core's changes arrive in the
  `ai-factory-base` template and are applied the same way.
- Footer: `**Version**: 1.0.0 | **Ratified**: [RATIFICATION_DATE] | **Last
  Amended**: [LAST_AMENDED_DATE]`.

### 3. Sources section (spec FR-001, FR-010, FR-011, US2)

`templates/spec-sources.md` (appended after Assumptions):

```markdown
## Sources *(mandatory)*

<!--
  List every source this spec relies on, one row each. Source: SRC-NN@vN, issue #N,
  FR-NN / NFR-NN / ADR-NNNN, roadmap E<n> / US-NN, or an external URL.
  Reference: section, version, commit SHA or date. Replace the placeholder row; if
  the spec relies on nothing beyond its issue, write `None – <reason>`.
  CI `Spec artefacts` rejects an empty section or the placeholder row.
-->

| Source | Reference | Used for |
|---|---|---|
| [SRC-NN@vN, #N, FR-NN, ADR-NNNN or URL] | [section, version, SHA or date] | [what this spec takes from it] |
```

`scripts/ci/check_spec_artifacts.py`: for each new spec directory with `spec.md`
on the head (`git show <head>:<dir>/spec.md`), `sources_problem(text)`:
- find the line `## Sources` (optionally followed by ` *(mandatory)*`); missing →
  "`<dir>/spec.md`: no `## Sources` section";
- the section runs to the next `## ` heading; HTML comments removed;
- valid when a line matches `None – <reason>` (en dash or hyphen, non-empty
  reason) or a table row exists that is not the header, not the separator and has
  at least one cell not wrapped in `[...]`;
- otherwise "`<dir>/spec.md`: the Sources section is empty or still the
  placeholder".
Existing spec directories and lean pull requests are untouched (the rule runs
only over `new_dirs`). Tests: `scripts/tests/test_check_spec_artifacts.sh` gains
cases (filled row, `None – reason`, missing section, placeholder row, comment
only, empty reason); the existing fixtures add a Sources row so they stay green.

### 4. React preset (spec FR-004, US3)

- `plan-react.md`: `## Stack react (`web/`)` with a checklist the plan fills:
  screens and routes in `src/features/<f>/`; Zod schemas in `src/domain/` (shared
  by client, mocks, tests); MSW handlers in `src/mocks/` for every endpoint used;
  components from `src/components/ui/` and theme tokens only; end-to-end test per
  story ending with the axe scan; no import across features; cites
  `docs/tech.md` § Stack react and ADR-0024.
- `tasks-react.md`: `## Stack react: tasks per user story` – for each story:
  schema (+ unit test), MSW handler, feature components, end-to-end test with axe,
  `npm run lint` / `typecheck` / `test` / `e2e` green; a P1 prototype story also
  updates the demo script (`af-prototype`).

### 5. Bundles and the lock (spec FR-005, FR-008)

`bundle.yml` (schema 1.0): `id`, `name`, `version: 0.1.0`, `role: product
team`, `description`, `author: ai-factory-core`, `license: UNLICENSED` (as the
extension);
`requires.speckit_version: ">=1.4.5"`; `provides.extensions: [{id: ai-factory,
version: 0.1.0}]`, `provides.presets: [{id: ai-factory-base, version: 0.1.0,
priority: 10, strategy: replace}]` (+ `ai-factory-react`, priority 5). Bundle
`strategy` is the preset's install-level strategy, `replace` (composition
strategies are per template in `preset.yml`).

`.factory/speckit.lock.json` gains:
```json
"presets": [{"id": "ai-factory-base", "source": "speckit/presets/ai-factory-base", "priority": 10}],
"bundles": [{"id": "ai-factory", "source": "speckit/bundles/ai-factory"}]
```
For a product, init writes the lock with the stack's preset and bundle appended
(`speckit/...` paths stay core-relative, as for extensions).

### 6. `factory init` (spec FR-006, FR-007, US1, US3)

`generator/factory/init.py`:
- `speckit_layers(core, stacks) -> (presets, bundles)`: lock entries plus
  `ai-factory-<s>` per stack when the directory exists.
- `install_speckit(core, target, run, presets, bundles)`: after `specify init`
  and the extensions: `specify preset add --dev <core>/<source> --priority <p>`
  per preset, then `specify bundle install <core>/<source> --offline` per bundle.
- `plan()`: when not `skip_speckit`, adds `.specify/memory/constitution.md`
  (layer `preset ai-factory-base`) rendered from the base preset's template with
  `[PROJECT_NAME]` = product, both dates = today (ISO); and the product lock JSON
  with the stack entries. The file write loop runs after `install_speckit`, so it
  replaces Spec Kit's placeholder.
- Validation: a missing base preset or a template with leftover `[UPPER_CASE]`
  placeholders after rendering is an error (nothing written).

### 7. Core install and drift (spec FR-008, FR-009, US4)

- Install in core (commands documented in `docs/tech.md`):
  `uvx --from git+https://github.com/github/spec-kit.git@<commit> specify preset add --dev speckit/presets/ai-factory-base --priority 10`,
  then `… specify bundle install speckit/bundles/ai-factory --offline`; reinstall
  after a source change with `preset remove` + `add` (or `--force` if supported)
  and `bundle install … --refresh`.
- `scripts/ci/check_speckit_drift.py`:
  - step 3 becomes "extensions and presets": installed `.specify/presets/<id>/`
    equals `speckit/presets/<id>/` (same comparison as extensions, hint names the
    reinstall command);
  - new offline step "bundles": `.specify/bundle-records.json` has a record for
    every lock bundle at the source's `version` (read with a regular expression:
    the check stays standard library only); the components are compared by the
    online step, which reproduces `bundle-records.json`;
  - step 4 (online): the fresh install also adds the lock's presets and bundles;
    `PRESET_GLOBS` (`.specify/presets/**/*`, `.specify/presets/.registry`,
    `.specify/bundle-records.json`) are compared like extension files with
    volatile timestamps stripped.
  - Any other `.specify/` file the preset install changes (research R4) is
    handled by the same fresh-install comparison.
- Tests: new `scripts/tests/test_check_speckit_drift.py` for the preset copy
  comparison and the bundle record step (offline parts only).

### 8. CI and documents (spec FR-012, FR-013)

- `.github/workflows/ci.yml` `Init smoke`: after the `--ui none` product checks,
  assert `head -1 .specify/memory/constitution.md` is `# smoke Constitution`, no
  `[A-Z_]\+]` placeholder, `.specify/scripts/bash/resolve-template.sh
  spec-template --json` contains `## Sources`, and `bundle-records.json` has
  `ai-factory`; a second step runs init `--ui web --stack react` with Spec Kit
  (no npm) and asserts the react sections in the resolved plan and tasks
  templates and both bundles recorded.
- `docs/tech.md`: Spec Kit row (presets, bundles), init step 2, reinstall
  commands, "Not in v0" updated; `docs/structure.md`: `speckit/` tree and the
  ownership row; `docs/GLOSSARY.md`: bundle meaning (local bundle records pins);
  `stacks/common/template/AGENTS.md`: the constitution is the product's (amend
  with `/speckit-constitution`), every spec has Sources; `docs/requirements`:
  FR-17; `docs/adr/ADR-0027-…md` + index row.
- Template smoke: no workflow change; run locally because `stacks/common/` changes.

### 9. Python for template resolution (spec FR-014, implement clarification)

- With a preset installed, `resolve-template.sh` parses every `preset.yml` with
  PyYAML (`common.sh`, `_python3_command`: `$SPECKIT_PYTHON_EXECUTABLE` when it
  imports `yaml`, else `python3`). Verified 2026-11-30: without PyYAML the
  resolver exits with "PyYAML is required"; with the wrapper all four templates
  compose (≈0.6 s each, uv cache warm).
- `scripts/speckit-python` (POSIX sh, executable): `exec uv run --quiet
  --no-project --with pyyaml==6.0.4 python3 "$@"` (PyYAML pin of `docs/tech.md`).
- `.claude/settings.json` `env.SPECKIT_PYTHON_EXECUTABLE = scripts/speckit-python`
  (relative: Spec Kit commands run the resolver from the repository root).
- Products: the wrapper joins the common `managed:` list; `.claude/settings.json`
  is already managed. CI `Init smoke` exports the variable.
- ShellCheck covers the wrapper (`Shell scripts` job).

## Project Structure

### Documentation (this feature)

```text
specs/045-base-preset-react-bundle/
├── spec.md
├── plan.md
├── research.md
├── tasks.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
speckit/presets/, speckit/bundles/           new
generator/factory/init.py, generator/tests/test_init.py
scripts/ci/check_spec_artifacts.py, scripts/tests/test_check_spec_artifacts.sh
scripts/ci/check_speckit_drift.py (+ tests)
.factory/speckit.lock.json, .specify/presets/, .specify/bundle-records.json (installed)
.github/workflows/ci.yml
docs/, stacks/common/template/AGENTS.md
```

**Structure Decision**: Spec Kit primitives live next to the extension in
`speckit/`; stacks link to them by name.

## Risks

- Open pull requests in other sessions that add a spec without a Sources
  section fail `Spec artefacts` once this lands (the train updates them). They
  add the section; no exemption.
- Reinstall semantics of `preset add --dev` over an installed preset (`--force`
  or remove + add) and of `bundle install --refresh` are confirmed during
  implementation; the docs state the commands that worked.

## Complexity Tracking

None.
