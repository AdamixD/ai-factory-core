# Implementation Plan: Non-interactive `factory init`

**Branch**: `feat/512-noninteractive-init` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/512-noninteractive-init/spec.md`

## Summary

`factory init` takes every parameter by a flag or from `--answers <file>.yaml`, refuses a wrong
answers file, and without a terminal fails with the list of missing required parameters (product
name, target) and writes nothing; prompts stay only for a human at a terminal, with one new prompt
for the agent tools. One pure gathering function in `generator/factory_init.py` merges flags over
the file over prompts over defaults and collects every error before anything is written
([research.md](research.md) R1–R4). The generator tests cover all paths without a terminal, and CI's
`Init smoke` makes its product from an answers file with stdin from `/dev/null` and checks the
missing-parameter error (R5, R6). The `factory init v0` section of `docs/tech.md` and the roadmap
row US-47 follow.

## Technical Context

**Language/Version**: Python 3.11+ (`uv run --script`, as today)

**Primary Dependencies**: PyYAML 6.0.4 (already in the script header), `argparse`, `factory.profile.parse_agents`

**Storage**: files: the answers file (read only); the product directory (unchanged writer `factory.init.init`)

**Testing**: `unittest` in `generator/tests/test_init.py` (in-process with patched stdin/`input`, one subprocess with stdin from `/dev/null`); CI `Init smoke`

**Target Platform**: macOS and Linux shells, GitHub Actions `ubuntu-latest`

**Project Type**: command-line tool of the generator

**Performance Goals**: none beyond today's (the gathering adds one YAML read)

**Constraints**: nothing written on any usage error (exit 64); exit codes and existing flags unchanged (ADR-0074, not breaking)

**Scale/Scope**: one script (~100 lines → ~200), its tests, one CI job, one docs section, one roadmap row

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- I (spec-driven, built with itself): full path, spec 512, issue #512, roadmap US-47 – pass.
- II (`docs/` living state): the `factory init v0` section of `docs/tech.md` and the roadmap row US-47
  change in the same pull request; no other doc describes init's parameters (`docs/structure.md`
  names the script only) – pass.
- III (stable IDs): no new FR, NFR, ADR or roadmap ID; FR-61 and ADR-0101 stay `proposed` – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source, two agents): no generated file changes; the agent tools rule stays in
  `parse_agents` – pass.
- VI (guardrails are checks): generator tests and the CI init smoke check the behaviour – pass.
- VII (decisions recorded): Clarifications of the spec; ADR-0101 S3 is the decision – pass.
- VIII (English, attributed, reviewable): artefacts in English; commits with `Co-Authored-By` – pass.

Post-design re-check: unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/512-noninteractive-init/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/cli.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
generator/
├── factory_init.py          # gathering: flags, --answers, prompts, errors; docstring and --help
├── factory/init.py          # unchanged (Request, plan, init)
└── tests/test_init.py       # new cases: answers file, precedence, errors, no terminal, prompts
.github/workflows/ci.yml     # Init smoke: first init step from --answers </dev/null; missing-parameter step
docs/tech.md                 # only the `factory init v0` section
docs/roadmap.md              # only the row US-47 (planned → done)
```

**Structure Decision**: the change stays in the command-line layer of the generator; the library
`factory/init.py` keeps receiving a complete `Request`. Files outside the US-47 ownership (US-45's
and T-76's) are not touched; `docs/tech.md` only in its init section, as the coordinator allowed.

## Complexity Tracking

No violations.
