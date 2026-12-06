# Implementation Plan: An item becomes ready only when its context is in the repository

**Branch**: `feat/205-roadmap-ready-context` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Make `af-roadmap` promote an item to `ready` only with its context in the repository, give issue
bodies a fixed layout, and let CI `Roadmap` refuse the offline-visible case: a `ready` row
without an issue that cites nothing in the repository.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`skills/`, `scripts/`) |
| III. Stable IDs | Pass – no new ID; cites FR-31, ADR-0044, ADR-0040, ADR-0043 |
| VIII. English | Pass |

## Design

1. `skills/af-roadmap/SKILL.md`: step 3 gains the condition "context in the repository" for
   `ready` and a bullet that defines it (issue body sections, or the row's FR, ADR, spec or
   `docs/` citation; never a `vault:` trace or URL), what to do when it is missing, the rule for
   items already `ready` whose issue lacks sections, and the behaviour without `gh`. Step 4
   proposes issues for items held back for missing context and section additions for thin
   `ready` issues, with bodies in the layout. The core section says a trace is never context.
   `uv run generator/factory_sync.py` regenerates `.claude/skills/`.
2. `references/roadmap-format.md`: a section "Issue body" with the layout (Summary, Context,
   Scope, Decisions already made, Open questions, Acceptance, then FR, After, Roadmap lines) and
   the CI part; the Notes column and the `ready` state point to it.
3. `scripts/ci/check_roadmap.py`: error 11 – a `ready` row with Issue `–` passes only with an FR,
   an `ADR-NNNN` whose file exists in `docs/adr/` (in a product, `core ADR-NNNN` does not count),
   or an existing path under `docs/` or `specs/` in Item or Notes. `Item` keeps the Item text.
   Tests in `scripts/tests/test_check_roadmap.py`. Core's roadmap and every eval fixture state
   still pass.
4. Eval: fixture state `core-vault-only` (core with an injected `planned` item without FR, ADR,
   issue, only a `vault:` trace, and with stub issue bodies in the layout except one `ready`
   item's); eval `en-core-vault-only`; results in `evals-results.md`.
5. `docs/roadmap.md`: US-16 `in-progress` (only this row).
