# Implementation Plan: Deferred-findings gate at core's stage moves

**Branch**: `feat/212-deferred-gate-in-core` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

## Summary

Remove the `kind: product` exception of the gate `deferred-findings` (ADR-0054) from the router
and the skills, as ADR-0059 decides, and prove it with script tests and two evals.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `skills/`) |
| III. Stable IDs | Pass – no new ID; cites ADR-0054, ADR-0059 |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. `scripts/factory_status.py`: the gate condition drops `kind == "product"`; `deferred_step`
   always ends with "due at the next stage move (core ADR-0054)".
2. `scripts/tests/test_factory_status.py`: the core test now expects the gate; a new test checks
   no gate with zero and with `null` (a failing `gh`).
3. `skills/af-roadmap/SKILL.md`: the core section says step 2 checks the tag and the open
   deferred findings, and that they block a core stage move; step 2 cites ADR-0059.
   `skills/af-factory/SKILL.md` and `references/status.md`: no "in a product" / "never in core".
   `uv run generator/factory_sync.py` regenerates `.claude/skills/`.
4. `docs/tech.md`: the router paragraph names the gate in products and core.
5. Evals: fixture state `core-deferred` in `skills/af-roadmap/evals/fixture/fixture.py` (core,
   an annotated tag `v0.1.0` on a local `main`, an open Task "Deferred review findings of #161"
   in the stub), reused by `skills/af-factory/evals/fixture.py`; evals
   `en-core-gate-deferred` (`af-roadmap`) and `en-core-deferred` (`af-factory`); results in
   `evals-results.md`.
6. `docs/roadmap.md`: T-15 (#211, merged in #213) done, T-16 in progress.
