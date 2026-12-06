# Implementation Plan: Generated policies index `.factory/policies.md` in products

**Branch**: `feat/187-policies-index` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Move the check finders of CI `MUST coverage` into the generator, render a tool-neutral
`.factory/policies.md` and copy the policies' artefacts in `build()` for product profiles, and
point the standards axis at the index (ADR-0058).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`generator/`) |
| III. Stable IDs | Pass – no new ID; cites ADR-0058, FR-03 |
| VI. Guardrails | Pass – no rule changes; products receive the full text of their rules |
| VIII. English | Pass (the maintainer's answers recorded in English) |

## Design

1. `generator/factory/evidence.py` (new): the check finders moved from
   `scripts/ci/check_must_coverage.py` without changing their behaviour – `Check`, `ID`,
   `files_under`, `test_files`, step names of a workflow file, test names of a Python file (`ast`,
   skip decorators) and of a TypeScript file (titles in code). `check_must_coverage.py` imports
   them (one implementation, spec FR-002); its layers, scope logic and messages stay.
2. `generator/factory/index.py` (new): `render(core, policies, profile) -> dict[str, bytes]` for a
   `kind: product` profile, `{}` otherwise:
   - checks of the common layer and each selected stack: steps of their `managed:` entries whose
     target is under `.github/workflows/` (product path = the entry's target), tests of
     `stacks/<name>/template` listed as init copies them (`layer_files`, not the git listing of
     CI `MUST coverage`; review round 1) (product path = `<directory>/<rel>`, common: `<rel>`);
     an unreadable workflow or test of core is a sync error;
   - `.factory/policies.md`: a generated header, per policy `## <domain>` with its source
     (`policies/<domain>/POLICY.md` version), where it applies (always / file classes) and its
     artefacts; per rule `### <ID>` with level, sentence, rationale and `Checks:` (each check's
     name and product path, or `none – review only`);
   - `.factory/policies/<domain>/<file>`: byte copies of every file beside `POLICY.md` of a policy
     that reaches the product.
   `existing(target)` lists `.factory/policies.md` and the files under `.factory/policies/`.
3. `generator/factory/__init__.py` `build()`: adds the index output and its existing files beside
   the targets (the shared step, after `Profile.policies`); `sync()` writes and removes them like
   other owned files (empty directories under `.factory/policies/` removed).
4. Tests: `generator/tests/test_evidence.py` is not needed – the moved code keeps its tests in
   `scripts/tests/test_check_must_coverage.py`; `generator/tests/test_index.py` – rules that apply
   only, fields, checks found from a fake core's workflow step and template test with product
   paths, `none` without checks, artefacts copied only for received policies, nothing for
   `kind: core`; `test_sync.py` – init/sync of a product writes the index from core's policies
   (React: no GR-ERR-003/004; GR-LOG-001 lists its checks where a stack has them), orphaned
   artefact removed, `--check` reports a changed index.
5. Docs: `skills/af-code-review/references/axis-standards.md` (product without generated rules →
   `.factory/policies.md`); `policies/README.md` "Where a rule reaches" row current;
   `docs/tech.md` generator outputs; `docs/structure.md` if it lists `.factory/` files;
   `stacks/common/template/AGENTS.md` names the index where it names the rules; `docs/roadmap.md`:
   US-09 done.
6. `uv run generator/factory_sync.py` – core's own output changes only by the copied skill
   reference (`.claude/skills/af-code-review/`).

Shared files touched minimally (noted in the PR): `scripts/ci/check_must_coverage.py` (imports the
moved finders), `stacks/common/template/AGENTS.md`, `skills/af-code-review/references/axis-standards.md`.
