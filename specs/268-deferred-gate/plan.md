# Implementation Plan: Deferred review findings due before v0.2.0

**Branch**: `chore/268-deferred-gate` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

Fix the deferred findings that fall due at the move to v0.2.0 (ADR-0054, ADR-0059), each with a
regression test where it changes code; correct `docs/` where a spec directory on the merge base
is immutable (NFR-10).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `generator/`, `stacks/`) |
| III. Stable IDs | Pass – no new ID; cites ADR-0054, ADR-0059, ADR-0064, ADR-0065 |
| VIII. English | Pass |

## Design

1. `scripts/ci/check_must_coverage.py`: `rule_scope(rule)` returns `rule.scope` or `("org",)`;
   the script already imports the generator (`sys.path` to `generator/`), so no new dependency
   (#257 R3-1). `generator/tests/test_sync.py`: two blank lines (#257 R3-2).
2. `scripts/ci/sync_exemption.py`: `drift_excluded` and `lock_tag` raise `Unreadable` for an
   existing but unparsable file; `exemption` returns `(False, reason)` (#268 R4-2).
3. `stacks/common/managed/core-sync.yml`: the merge-base lock is parsed without `|| true`; a
   parse error fails the step (#268 R4-5).
4. `generator/factory/speckit.py`: `owned()` records a linked base as the link and does not
   glob a linked `.claude` or `.claude/skills`; `refuse_linked_parents()` runs in
   `product.apply` right after the install and in `speckit.apply` (#268 R4-6, R5-2).
5. Tests for `same()` and `owned()` link branches (#268 R5-1).
6. Docs: `stacks/README.md`, `docs/tech.md` (stack refusals, exemption, `Core sync`, sync
   refusal, `develop-pr`, first-sync line), `docs/roadmap.md` T-23.
7. Not changed: the copy block of `sync_exemption.py` repeated in four managed workflow steps
   (#268 R4-4). A shared script or composite action would itself have to come from the merge
   base, and `test_core_sync_job.py` pins the block's text per step; three lines per step are
   cheaper than that indirection. `specs/199-*` and `specs/203-*` stay as they are (NFR-10).
