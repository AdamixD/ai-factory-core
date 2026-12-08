---
status: accepted
date: 2026-11-30
decision-date: 2026-11-30
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0005
---
# ADR-0027 Base preset, product constitution and bundles installed from core

## Context and Problem Statement
ADR-0005 chose Spec Kit presets, the `ai-factory` extension and per-stack bundles,
installed in products from a local path. Products created by `factory init`
(FR-11) still start with Spec Kit's placeholder constitution, so plan and analyze
check no principles, and the rule that `contracts/openapi.yaml` is the only API
canon (ADR-0024, NFR-09) exists only as a check. Specs do not name the sources
they rely on, although source materials are versioned evidence (ADR-0023).

Verified on Spec Kit 1.4.5 (`6ba8bee`, `specs/045-base-preset-react-bundle/research.md`):
- `specify init` seeds the constitution once; installing a preset never rewrites
  it (only the opt-in upstream preset `constitution-sync` does).
- Templates compose by priority with `replace`, `prepend`, `append` or `wrap`;
  the Spec Kit commands read the composed template.
- A local bundle carries no component payloads; it installs components only from
  Spec Kit's own package or catalogs, and records the pinned set.
- With any preset installed, template resolution parses `preset.yml` with PyYAML
  in Python 3 (`$SPECKIT_PYTHON_EXECUTABLE` if it imports `yaml`, else `python3`).

How does the product constitution reach a product, how do specs name their
sources, and how are presets and bundles installed from core?

## Decision Drivers
- No fork and no hand edits of installed files (ADR-0005, constitution IV).
- The product owns its constitution after init (ADR-0013, ADR-0022).
- Core uses what it ships (ADR-0014).
- `must` rules are checks (constitution VI).
- Installation works offline from core's working tree.

## Considered Options
1. Base preset with `constitution-template` written once by init; `append`
   contributions; local bundles installed after their components; a wrapper for
   Python with PyYAML
2. The upstream `constitution-sync` preset to materialise and refresh the
   constitution
3. The constitution as a managed file overwritten by product sync
4. A private Spec Kit catalog that serves the presets and bundles

## Decision Outcome
Chosen option: "1", because it uses only supported primitives, gives the
product its constitution on day one and leaves it the owner.

- **Presets.** `speckit/presets/ai-factory-base/` (every product and core):
  `constitution-template` (the product constitution, principles I–VIII, Quality
  Gates, Governance; placeholders `[PROJECT_NAME]`, `[RATIFICATION_DATE]`,
  `[LAST_AMENDED_DATE]`) and `spec-template` `append` (a `## Sources` table).
  `speckit/presets/ai-factory-<stack>/` (now `react`): `append` to
  `plan-template` and `tasks-template`. Contributions `append` so upstream
  template changes still arrive on a Spec Kit upgrade. Priorities: base 10,
  stack 5.
- **Bundles.** `speckit/bundles/ai-factory/` (extension and base preset) and
  `speckit/bundles/ai-factory-<stack>/` (plus the stack preset), exact versions.
  A stack links to its preset and bundle by name; the stack package contract of
  ADR-0024 is unchanged.
- **Installation.** `specify init`, then `extension add --dev`, `preset add --dev
  --priority <p>` and `bundle install <dir> --offline` in that order: the bundle
  only records and checks the pinned set. `.factory/speckit.lock.json` lists
  extensions, presets and bundles; init writes the product's lock with its stack
  layers. Core installs the base preset and bundle from HEAD; the drift check
  compares installed presets with their sources, the bundle records with the
  bundle versions, and a fresh install with everything installed.
- **Constitution.** `factory init` writes the base preset's template to
  `.specify/memory/constitution.md` with the product name and date. The file is a
  template file (ADR-0022): the product amends it with `/speckit-constitution`
  by pull request; core's changes arrive in the preset template and are applied
  the same way. Core keeps its own constitution.
- **Sources.** CI `Spec artefacts` fails a pull request that adds a spec whose
  `## Sources` section is missing, empty or still the placeholder; `None –
  <reason>` is allowed. Existing specs are not checked (history is immutable).
- **Python for resolution.** The managed script `scripts/speckit-python` runs
  `uv run --no-project --with pyyaml==6.0.4 python3`; `.claude/settings.json`
  sets `SPECKIT_PYTHON_EXECUTABLE` to it. Other agents and terminals export the
  variable.

### Consequences
- Good: every product starts with a constitution that plan and analyze check,
  including the API canon.
- Good: every new spec traces to its sources, checked in CI.
- Good: a stack adds its Spec Kit layer as two directories, without changing the
  stack package contract.
- Good: no catalog, tokens or network for the local parts.
- Bad: the bundle is bookkeeping only; the install order is ours to keep.
- Bad: template resolution needs `uv` (or Python with PyYAML) once a preset is
  installed; GitHub Copilot needs the variable exported (F2.5).
- Bad: a product applies core's constitution changes by hand with
  `/speckit-constitution`; product sync (F2.3) updates the presets, not the file.
- Bad: specs in flight without a Sources section fail `Spec artefacts` after
  this lands.

### Confirmation
- `generator/tests/test_init.py` (`SpecKitLayers`, `CoreSpeckitLayers`),
  `scripts/tests/test_check_speckit_drift.py`,
  `scripts/tests/test_check_spec_artifacts.sh`.
- CI `Spec Kit drift` (presets and bundles in core) and `Init smoke` (product
  constitution, Sources in the resolved spec template, react sections and both
  bundles in a react product).

## Pros and Cons of the Options

### 1. Base preset, init writes the constitution, local bundles
- Good: supported primitives only; product ownership; offline.
- Bad: install order and the Python wrapper are core's to maintain.

### 2. `constitution-sync`
- Good: refreshes an unchanged generated constitution automatically.
- Bad: wraps `/speckit-constitution` with propagation into templates and command
  files, which upstream advises against for organisation presets; a second
  source of truth.

### 3. Managed constitution
- Good: no drift between products.
- Bad: products cannot amend their principles; contradicts ADR-0013.

### 4. Private catalog
- Good: `specify bundle install <id>` installs payloads.
- Bad: rejected in ADR-0005 (two channels, tokens, network).

## More Information
- Refines ADR-0005 (mechanism and distribution in core); related: ADR-0013,
  ADR-0014, ADR-0019, ADR-0022, ADR-0023, ADR-0024, ADR-0025, ADR-0026; FR-02,
  FR-11, FR-17, NFR-01, NFR-08, NFR-09; roadmap F1.6 (PR 4 of 5), F2.3, F2.5.
- Feature: issue #45, `specs/045-base-preset-react-bundle/`.
