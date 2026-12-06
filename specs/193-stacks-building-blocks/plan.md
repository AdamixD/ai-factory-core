# Implementation Plan: Stacks as building blocks

**Branch**: `feat/193-stacks-building-blocks` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Replace the profile's `ui` and the stack key `ui: true` with capabilities: `provides:` in
`stack.yaml`, validated by the generator, published to products by `factory sync` in
`.factory/capabilities.json`, and used for skill selection (`provides:<capability>`), file
class `ui`, the one-backend rule, the roadmap stages and the router. Add the package
isolation check, the glue mechanism of the common layer and `stacks/README.md` with the
package and backend contracts; migrate core's profile, the eval fixtures, the skills, the
docs and CI `Init smoke` / `Template smoke`; FR-35 and FR-36 replace FR-11 and FR-13.

## Technical Context

Python 3.11+ with PyYAML in `generator/` (run through `uv`), the standard library in
`scripts/ci/` and `scripts/factory_status.py` (they run in products without dependencies, so
they read the JSON file, never `stack.yaml`). Tests: `unittest` with fixture repositories
(`generator/tests/helpers.py`); backend packages are fixtures, because no `fastapi` package
exists until US-04.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (grilling, specify, clarify, plan, tasks, analyze, implement) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md`, register, roadmap row US-02 in this pull request |
| III. Stable IDs | Pass – FR-11 → `deprecated (→ FR-35)`, FR-13 → `deprecated (→ FR-36)` on the maintainer's instruction; citations move |
| VI. Guardrails are checks | Pass – the composition rules are refusals of the generator with tests; isolation is checked by `factory sync --check` in CI |
| VII. Decisions recorded | Pass – ADR-0047 accepted; feature-scoped decisions in the spec's Clarifications |
| VIII. English, attributed | Pass |

## Decisions

1. **Capabilities in `profile.py`.** `CAPABILITIES = ("ui", "api")`. `stack_provides()` validates
   `provides:` (a list of known, unique capabilities; the common layer declares none), refuses
   the old key `ui` ("replaced by `provides: [ui]`, ADR-0047") and `provides: [api]` with a
   directory other than `api`. `StackOptions.ui` becomes `provides`; `catalogue:` and file
   class `ui` need `ui` in it. An optional `dev-port:` (integer 1024–65535) is validated for
   the glue.
2. **One backend.** `load_profile` and init's `plan` refuse two packages providing `api`:
   "two packages provide `api`: <a> and <b> (one backend per product, ADR-0047)". Init runs
   it before the directory-collision check so the cause is named.
3. **Profile.** `Profile` gets `provides` (stack → capabilities, profile order) and the union
   `capabilities`; `Profile.selects` passes the union to `scope.matches`.
4. **Scope selector** `provides:<capability>` in `scope.py` (grammar, validation against
   `CAPABILITIES`, matching). `af-ui` and `af-prototype` use `provides:ui`.
5. **`.factory/capabilities.json`** (schema 1, `provides` sorted union, `stacks` mapping) is
   rendered in `build()` (tool-neutral, beside the target's files), so `compare` reports it
   missing or stale like every generated file. Core gets one too (`provides: []`).
6. **Profile migration.** `build()` adds `.factory/factory.yaml` to the expected output when
   it has a top-level `ui:` line: the same bytes without that line (regex on `^ui:` at column
   0, so core's nested `file-classes.ui` stays). `--check` reports it as `differs`, sync writes it.
7. **Isolation check.** When sync runs on core itself (`target == root`, which has
   `stacks/`), every text file under `stacks/<a>/` (the common layer included, skipping
   `IGNORED` directories and binary files) is searched for another package name `b` as a
   case-insensitive word; each hit is an error naming the file and `b`.
8. **Glue.** `stacks/common/stack.yaml` may list `glue: [{needs: [<cap>...], template: <dir>}]`.
   Init copies a glue template to the product root only when the product provides every
   capability in `needs`, replacing `{{<capability>.directory}}` and
   `{{<capability>.dev-port}}` with the providing package's values; any other placeholder,
   or a value no package declares, is an error. Core ships no glue entry yet (US-05).
9. **Roadmap stages.** `check_roadmap.py` reads `.factory/capabilities.json`
   (`profile_provides()` → tuple or `None`); `stages_for(kind, provides)` returns core's
   stages for `kind: core`, the prototype list when `ui` is provided or the file is missing,
   else the list without P1 and P2. The basis reads `provides: [ui]`, `provides: []` or
   `provides: unknown (no .factory/capabilities.json)`. The router reports
   `profile.provides` (a list, or `null` when unknown).
10. **Init CLI.** `--ui` is removed from `Request`, the profile template and the CLI; a hidden
    `--ui` stops with exit 64 and "`--ui` is gone (ADR-0047): the shape follows from
    `--stack`". The interactive prompt no longer asks for it.
11. **Docs and requirements.** `stacks/README.md` (package contract, backend contract, glue,
    isolation); `docs/tech.md` (stack packages, init, sync outputs); `docs/structure.md`
    (`stacks/README.md`, `.factory/capabilities.json`); `AGENTS.md` (template smoke command);
    GLOSSARY term "capability"; FR-35, FR-36 appended, FR-11 and FR-13 deprecated, citations
    moved; roadmap row US-02 `in-progress` in the first commit and `done` before merge,
    US-03 cites FR-35 instead of FR-11.
12. **CI.** `.github/workflows/ci.yml` loses `--ui` in `Init smoke` and `Template smoke`
    (announced to the coordinator) and cites FR-35/FR-36; no new job.

## Project Structure

### Documentation (this feature)

```text
specs/193-stacks-building-blocks/
├── spec.md
├── plan.md
├── tasks.md
├── review.md
└── checklists/requirements.md
```

### Source Code (repository root)

```text
generator/factory/{profile,scope,init,__init__}.py, generator/factory_init.py
generator/tests/test_{init,sync,catalogue,agents,capabilities}.py
stacks/README.md, stacks/react/stack.yaml, stacks/common/{stack.yaml,template/.factory/factory.yaml}
scripts/ci/check_roadmap.py, scripts/factory_status.py, scripts/tests/test_{check_roadmap,factory_status}.py
skills/{af-ui,af-prototype,af-roadmap,af-derive-model}/…, eval fixtures of af-roadmap, af-factory, af-code-review, af-intake, af-ui
.factory/{factory.yaml,capabilities.json}, docs/{tech,structure,GLOSSARY,roadmap}.md, docs/requirements/requirements.md
.github/workflows/ci.yml, AGENTS.md
```

## Complexity Tracking

None.
