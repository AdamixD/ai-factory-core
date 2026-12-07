# Implementation Plan: CI that skips only what a change cannot affect

**Branch**: `chore/202-ci-skip-rules` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

One standard-library script decides which heavy CI work a change can affect; a light job
`CI scope` runs it, and the heavy jobs follow its outputs step by step, so their checks always
report. The same script, managed into products, gates the work of `Web`. `review.yml` reads the
earlier runs of the head to skip an edit that leaves the review lines unchanged.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`.github/`, `scripts/`, `stacks/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md` |
| III. Stable IDs | Pass – no new ID; cites ADR-0061 |
| VIII. English | Pass (the maintainer's Polish words quoted as data) |

## Design

1. `scripts/ci/ci_scope.py`: lists `DOCS`, `INIT_ONLY`, `TEMPLATE` (core), `PRODUCT_DOCS`,
   `PRODUCT_NOT_DOCS`; subcommand `paths` (rules 1–4; changed paths from the merge base) and
   `review` (rule 6: fingerprint of the review lines; skip only when the latest completed,
   not cancelled `Review record` of the head passed and left the same `Review fingerprint`
   notice). Output `key=value` for `$GITHUB_OUTPUT`. `CHANGELOG.md` is one commented line,
   added once ADR-0060 is accepted with it.
2. Core `ci.yml`: `schedule` (nightly, default branch `develop`); `concurrency` cancelling older
   pull request runs only; job `CI scope` (head checkout, the merge base's copy of the script on
   a pull request); `Init smoke` and `Template smoke` `needs: scope`, a first step with the
   notice and `if:` on every other step; `Template smoke`'s image is empty when skipped (the
   runner treats an empty image as no container: no image pull). `Init smoke` checks the react
   product's `CI scope` and its copy of the script.
3. Product `stacks/react/managed/ci.yml`: the same `CI scope` (profile `product`, rules 3 and 4),
   `Web` pattern and nightly schedule; `stacks/common/stack.yaml` manages `scripts/ci/ci_scope.py`.
4. Core `review.yml` and the managed `stacks/common/managed/review.yml`: `Review record` gets `checks: read`, a scope step with the base branch's
   copy of the script that always leaves the fingerprint notice, and runs the check unless
   skipped; `Review summary` is skipped by its job condition after a skip.
5. `scripts/tests/test_ci_scope.py`: decisions, list overlap and existence, the generator's
   input roots never in `DOCS` and `INIT_ONLY` naming generator inputs, managed sources never
   skipped, every step of a skippable job conditioned, no `paths:` filters, rule 6 cases, and the
   scope steps of all four workflows run in a scratch repository whose branch widens the
   script, proving the base's copy decides.
6. Docs: `docs/tech.md` section, `docs/structure.md`, the product's `docs/tech.md` (common
   template, react section); roadmap T-08 and T-09 in progress.

Out of scope: the self-hosted runner (only for a private repository), the forecast of minutes
(in the pull request description).
