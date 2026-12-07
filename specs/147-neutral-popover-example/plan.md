# Implementation Plan: Neutral example in the catalogue showcase popover

**Branch**: `fix/147-neutral-popover-example` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

Replace the price example in the showcase popover with a definition of "Draft", a term the showcase already uses (badge, form switch, toast), then take the new baselines from CI.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`fix/`) |
| II. `docs/` living state | Pass – `docs/` does not name the example |
| III. Stable IDs | Pass – no new ID |

## Design

1. Title "Draft", description "A version you can still change. It goes for approval only when you submit it." – no number, currency or date; consistent with the switch "Drafts are not sent for approval."
2. The end-to-end test waits for the new description; the state name `popover open` stays, so only its baselines change.
3. Baselines: `npm run e2e:accept -- <run id>` in `stacks/react/template/` from a CI run of the branch.
