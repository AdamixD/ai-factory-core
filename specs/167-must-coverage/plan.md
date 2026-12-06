# Implementation Plan: MUST coverage per layer and the amendment of constitution principle VI

**Branch**: `chore/167-must-coverage` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

One script decides, from the policies and the stack packages, where each `MUST` rule applies and
finds the checks named with its ID there; CI fails on a gap. The two `MUST` rules without any check
(GR-GIT-003, GR-GIT-004) get checks, the existing checks of GR-GIT-001 and GR-GIT-005 cite their
IDs, stack `react` proves GR-ERR-001 and GR-ERR-002 by ID, and constitution VI states the rule.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`scripts/`, `.github/`, `stacks/`, `policies/`, `.specify/memory/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md`, `stacks/README.md`, roadmap |
| III. Stable IDs | Pass – no new ID; rules keep their IDs |
| VI. Guardrails are checks | Amended here (1.3.0 → 1.4.0); core passes its own new check |
| VIII. English | Pass (the maintainer's Polish answers quoted as data) |

## Design

1. `scripts/ci/check_must_coverage.py` imports `generator/factory/policies.py` and `scope.py`
   (one parser, unique IDs) and needs PyYAML and skills-ref through `uv run`, like the generator.
   Layers `core`, `common`, one per stack package; applicability per the spec's edge cases.
   Evidence: CI step names of the layer's workflows (for a package, the `managed:` entries copied
   to `.github/workflows/`) and test names of the layer's tests; never comments. TypeScript files
   pass through a small scanner that blanks comments and marks string literals, so only a call in
   code counts; `.skip`, `.todo`, `.fails` do not. Python test files are read with `ast`, so names
   come only from definitions and a skip decorator on a test or an enclosing class (on one or
   several lines) removes it. In a git work tree the files are the tracked and new unignored ones. `--list` prints
   the map (US-09 can reuse `coverage()` for "the checks that cite the ID").
2. `scripts/tests/test_check_must_coverage.py`: fixture repositories (core, common, a UI and an API
   stack) and a run on core itself; skipped by the plain `unittest discover` without PyYAML,
   run by the CI step.
3. GR-GIT-003: `check_commits.py --head-branch` (the managed script), a second step in job
   `Commit messages` of core and of `stacks/common/managed/ci.yml`. The slug allows a version's
   dots because `scripts/release.py` names `chore/<n>-release-vX.Y.Z`; the rule's sentence says so.
4. GR-GIT-004: `scripts/ci/check_pushed_via_pr.py` in a new job `Through a pull request` on pushes.
   It compares the first-parent commits with the `merge_commit_sha` of recently updated merged
   pull requests into the branch, because "List pull requests associated with a commit" returns
   only open pull requests for a commit outside the default branch (a release merge on `main`).
   A push whose previous tip is not an ancestor of the new one rewrote the branch: no pull
   request merged that change, so it fails too.
   Managed into products through `stacks/common/stack.yaml`. A skipped job on pull request events
   is accepted by the merge train (`success|skipped|neutral`).
5. Policies: `logging` gets `scope: provides:api` (0.2.0); GR-ERR-003/004 the note
   `(scope: provides:api)` (0.2.0); GR-GIT-003's sentence names the version's dots (0.1.1).
   `factory sync` regenerates `.claude/rules/af-git.md`.
6. `react`: `eslint.config.js` states `no-empty` (`allowEmptyCatch: false`) and
   `preserve-caught-error` (`requireCatchParameter: true`); `eslint.rules.test.ts` tests named
   GR-ERR-001 and GR-ERR-002 check `calculateConfigForFile` for source, catalogue, end-to-end and
   script files and the behaviour.
7. Constitution VI (1.4.0) with the Sync Impact Report; the product template's principle VII
   checked and left unchanged (recorded in the report).
8. Docs: `docs/tech.md` (new section, branch protection table, commit messages), `docs/structure.md`,
   `stacks/README.md`, `AGENTS.md` checks, the product template's `docs/tech.md`, roadmap T-04.

Out of scope: per-rule filtering in the generator (US-08), the policies index (US-09), the review
rule (US-06), the `fastapi` checks (US-04 covers its rules against this script).
