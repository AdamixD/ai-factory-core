# Implementation Plan: Golden mutations leave the cheap checks green

**Branch**: `fix/248-golden-cheap-checks` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Finding R4-1 of #195 (plan decision 8 of spec 195): a mutation that also breaks an unrelated gate went unnoticed.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`fix/`) |
| II. `docs/` living state | Pass – no behaviour change that `docs/` describes |
| III. Stable IDs | Pass – no new ID |

## Design

Each `Mutation` has `breaks`, the cheap checks it is expected to fail (default none); after the mutation's own command, `CHEAP = (ruff, import layers)` are rerun and compared. The slower checks (mypy, tests, database, gates) are not rerun: too slow per mutation.
