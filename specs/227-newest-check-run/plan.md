# Implementation Plan: The merge train counts only the newest run of each check

**Branch**: `fix/227-newest-check-run` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

`CHECK_RUNS_JQ` of `scripts/merge-pr.sh` dropped only a superseded `cancelled` run, so a superseded failure (#225) and a manual dispatch run on the base tip (develop 4e250c0) blocked the train. The filter now keeps the newest run per check and only the events of pull requests and pushes.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`fix/`, `scripts/`) |
| II. `docs/` living state | Pass – `docs/tech.md` (merge train row), `docs/runbooks/merge-train.md`, `docs/runbooks/product-sync.md` (dry run) |
| III. Stable IDs | Pass – no new ID |

## Design

- `checks_state` reads the commit's check runs and its workflow runs (`actions/runs?head_sha=<sha>&per_page=100`) and filters with `jq --argjson wf`. The jq filter maps check suite id → event and workflow path (without `@ref`), drops GitHub Actions runs of other events, groups by `[app, path, event, name]` and keeps `max_by(.id)`.
- `jq` is checked at start like `gh`.
- Fake `gh` of the three train tests returns JSON for the two reads (they used to return filtered lines).
- Not changed: `core_sync_source`, the polling, exit codes.
- Limit: two jobs with the same name in one workflow and event collapse into one check (GitHub shows them as one name too); 100 check runs and 100 workflow runs per commit, as before.
