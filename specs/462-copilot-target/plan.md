# Implementation Plan: The `copilot` target of `factory sync`

**Branch**: `feat/462-copilot-target` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/462-copilot-target/spec.md`

## Summary

A second generator target, `generator/factory/targets/copilot.py`, renders from the same
policies, skills and agents as the Claude target: `.github/instructions/af-<domain>.instructions.md`
(`applyTo` from the domain's globs, the Claude rule's body), `.github/skills/af-*` (byte copies)
and `.github/agents/af-<name>.agent.md` (frontmatter rendered for Copilot, tool names mapped,
`include-custom-instructions: true`, the source's body). The profile key `agents:` (default both)
selects which targets render in `build()`; every target still reports its files on disk, so a
deselected target leaves only orphans. Because `--check`, orphan removal, product sync and its
manifest all come from `build()`, they cover the new target without changes of their own. The same
key selects the Spec Kit integrations that `install_speckit` installs, and `factory_init.py
--agents` writes it into a new product's profile. The CI init smoke asserts both product shapes.

## Technical Context

**Language/Version**: Python 3.11+ (generator, `uv run` with PyYAML and skills-ref).
**Primary Dependencies**: none new; Spec Kit 1.5.0 at the existing pin.
**Storage**: generated files under `.github/`; `.factory/factory.yaml` (`agents:`).
**Testing**: `generator/tests` (new `test_copilot.py`; init and product-sync cases with the fake
Spec Kit runner), the CI init smoke, a real local `factory init` of both product shapes.
**Target Platform**: macOS and Linux for core and CI; products are also worked on Windows (no
symbolic links, ADR-0087).
**Project Type**: generator of core.
**Performance Goals**: sync stays well under a second for core; the init smoke adds one
product-mode `--check` (one Spec Kit install).
**Constraints**: one source (ADR-0008); no Local-only field, prompt file or
`copilot-instructions.md` (ADR-0086); no `model` (ADR-0091); Spec Kit files are never edited
(constitution IV); generated files never hand-edited.
**Scale/Scope**: core gets 11 skills, 2 instructions files and 1 agent for Copilot.

## Constitution Check

- I. Spec-driven: issue #462, branch `feat/462-copilot-target`, spec, plan, tasks – pass.
- II. `docs/` living state: `docs/tech.md`, `docs/structure.md`, `AGENTS.md` lists and the
  roadmap row US-42 in the same pull request – pass.
- III. Stable identifiers: US-42, FR-58, ADR-0086, ADR-0087, ADR-0091; no new ID – pass.
- IV. Spec Kit untouched: only the integrations installed change, through Spec Kit's own commands;
  `.github/skills/speckit-*` is never written by the target – pass.
- VI. Policies as code: the instructions are generated from `policies/`, the same rules as the
  Claude rules – pass.
- VIII. English – pass.

## Research (Phase 0)

The facts are in the spec's Clarifications and in the vault research note of 2026-12-10 (VS Code
Copilot harness mechanics): agent frontmatter and tool names, `applyTo` as comma-separated globs,
`.github/skills` as the harness's skills location, `include-custom-instructions` from the Copilot
CLI changelog (unverified for VS Code, ADR-0091). A real `factory init` of both shapes at Spec Kit
1.5.0 confirmed that `--agents claude` installs only the `claude` integration
(`installed_integrations: ["claude"]`, no `copilot.manifest.json`, no `.github/skills`) and that
product-mode `--check --unreleased` passes for both.

## Design (Phase 1)

- **Profile** (`profile.py`): `AGENT_TOOLS = ("claude", "copilot")`, `parse_agents()` (shared by
  the profile, product sync and `factory_init.py --agents`) returns the tools in `AGENT_TOOLS`
  order, or all tools and one error; `Profile.agents`.
- **Targets** (`targets/__init__.py`): `targets()` returns Claude then Copilot; `build()` renders a
  target only when `profile.agents` lists it and always adds its `existing()` files.
- **Claude target**: `rules_body()` split out of `render_rules()` so both targets write the same
  body; `.factory/file-classes.json` moves to `build()` (tool-neutral).
- **Copilot target**: `TOOL_NAMES` (every `agents.TOOLS` entry), `render_instructions()`,
  `render_agent()` from new `Agent` fields (`description`, `tools`, `body`), `existing()` over
  `af-*` in `.github/instructions`, `.github/agents` and `.github/skills`.
- **Sync clean-up**: empty directories of an orphaned skill are removed below `.github/skills` as
  below `.claude/skills`.
- **Spec Kit**: `integrations(lock, agents)` in `init.py`; `install_speckit(..., agents)`;
  `Request.agents`; `speckit.fresh(..., agents)`; product sync reads `agents` from the product's
  profile (`Expected.agents`).
- **Init**: `factory_init.py --agents` (comma-separated, default both); `{{agents}}` in the
  template profile.

### Changes by file

| File | Change |
|---|---|
| `generator/factory/profile.py` | `AGENT_TOOLS`, `parse_agents`, `Profile.agents` |
| `generator/factory/agents.py` | `Agent.description`, `.tools`, `.body` |
| `generator/factory/targets/__init__.py` | both targets |
| `generator/factory/targets/claude.py` | `rules_body`; file classes moved out |
| `generator/factory/targets/copilot.py` | new |
| `generator/factory/__init__.py` | selection by `agents`; `.factory/file-classes.json`; skill-directory clean-up |
| `generator/factory/init.py`, `speckit.py`, `product.py` | integrations by `agents` |
| `generator/factory_init.py`, `generator/factory_sync.py` | `--agents`; docstring |
| `stacks/common/template/.factory/factory.yaml`, `.factory/factory.yaml` | `agents:` |
| `.github/workflows/ci.yml` | init smoke for both shapes |
| `.github/instructions/`, `.github/skills/af-*`, `.github/agents/` | generated in core |
| `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, `docs/roadmap.md` | documentation, US-42 row |
| `generator/tests/test_copilot.py`, `test_init.py`, `test_product_sync.py` | tests |

## Project Structure

### Documentation (this feature)

```text
specs/462-copilot-target/
├── spec.md
├── plan.md
├── tasks.md
└── review.md   (af-code-review)
```

### Source Code (repository root)

```text
generator/
├── factory/
│   ├── profile.py          # agents:
│   ├── agents.py
│   ├── __init__.py         # build(): targets by agents
│   ├── init.py, speckit.py, product.py
│   └── targets/
│       ├── __init__.py
│       ├── claude.py
│       └── copilot.py      # new
├── factory_init.py         # --agents
└── tests/test_copilot.py   # new
```

## Complexity Tracking

None: no new dependency, no new ID, no change to the manifest or exemption format.
