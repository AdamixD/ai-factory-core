# Implementation Plan: An af-code-review eval for axis data

**Branch**: `chore/111-data-axis-eval` | **Date**: 2026-12-02 | **Spec**: [spec.md](spec.md)

## Summary

A new fixture state `data-defects` builds the `af-roadmap` fixture at `p4`, releases the
catalogue on `develop` and checks out a work branch with two seeded data defects; a new eval
`en-data-defects` expects both as P1 findings on axis `data`.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (files outside `docs/`) |
| VII. Decisions | Pass – no new decision; ADR-0038 and ADR-0039 are accepted |
| VIII. English | Pass |

## Design

- `skills/af-code-review/evals/fixture.py`: state `data-defects`. It runs the `af-roadmap`
  fixture with `--state p4` (the other states keep `p3`), adds the issue to the `gh` stub as a
  User Story under E4, marks US-05 done and tags `v0.1.0` on `develop` (the catalogue in
  production), adds CR-001 with FR-09 (the approver) and roadmap item US-07, then on
  `feat/<n>-approver-and-functions`:
  - `docs/data-model.md`: `formula.approved_by_email` (`text`, null, length 3..320, rule: set
    when the formula is approved, Class `–` – defect M1; Origin FR-09, CR-001) and
    `raw_material.function` from `text` length 1..60 to the enumeration of the functions of
    SRC-03@v1; `docs/generated/schema.sql` regenerated with `scripts/data_model_ddl.py`;
  - `contracts/openapi.yaml`: read-only `Formula.approvedByEmail` (length 3..320) and the
    enumeration on `RawMaterial.function`, version 0.1.0 → 0.2.0; the roadmap gate names 0.2.0;
  - spec, plan and tasks: the spec names the breaking change, the plan the consumers and one
    migration that drops the length check and adds the enumeration's check in a single
    release, without the one-off check and without expand/contract (defect M2); a manual
    check task covers the scenarios.
  Every edit of a base file goes through `patch_file` (one anchor, else exit 1).
- `skills/af-code-review/evals/evals.json`: eval `en-data-defects`; the setup line names the
  new state and its defects M1, M2.
- `specs/111-data-axis-eval/evals-results.md`: one run of the eval.
