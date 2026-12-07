# Implementation Plan: Per-rule scope of guardrail rules in the generator

**Branch**: `feat/186-guardrail-scope` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Parse and validate the rule's scope note, select the rules that apply to the profile in
`build()` before the targets render, and drop the note from the generated line (ADR-0058).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`generator/`) |
| III. Stable IDs | Pass – no new ID; cites ADR-0058, FR-03 |
| VI. Guardrails | Pass – no rule changes; fewer rules reach products where they cannot apply |
| VIII. English | Pass (the maintainer's answer recorded in English) |

## Design

1. `generator/factory/policies.py`: `Rule.scope` – the note's selectors (`()` without a note),
   parsed by `parse_scope` with the known stacks; an invalid note is an error
   `<path>: <rule ID>: scope selector …`. `Rule.scope_note` stays (read by
   `scripts/ci/check_must_coverage.py`).
2. `generator/factory/profile.py`: `Profile.policies(policies)` – the policies whose scope selects
   the profile, each with the rules whose note selects it (`dataclasses.replace`), without
   policies left empty. `generator/factory/__init__.py` `build()` passes only these to every
   target: the step shared by all targets.
3. `generator/factory/targets/claude.py`: no own scope check; the rule line is
   `- <ID> <LEVEL>: <sentence>`.
4. Tests: `test_policies.py` – valid note parsed to selectors, free-text and unknown-selector
   notes fail; `test_sync.py` – note filters rules, no note line, empty policy not written, core's
   policies for a React product without GR-ERR-003/004 and for an `api` product with them.
5. Docs: `policies/README.md` ("Scope" and the anatomy) and `docs/tech.md` (the paragraph after
   the coverage map) say the generator filters by the note; `docs/roadmap.md`: US-08 done.
6. `uv run generator/factory_sync.py` – core's own output is unchanged (it receives no scoped rule).
