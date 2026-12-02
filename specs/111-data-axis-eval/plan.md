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
  fixture with `--state p4` (the other states keep `p3`), adds the issue to the `gh` stub,
  marks US-05 done in `docs/roadmap.md` and tags `v0.1.0` on `develop` (the catalogue in
  production), then on `feat/<n>-approver-and-functions`:
  - `docs/data-model.md`: `formula.approved_by_email` (`text`, null, length 3..320,
    Class `–` – defect M1; Origin FR-05) and `raw_material.function` from `text` length 1..60
    to `enum(emulsifier, emollient, humectant, preservative, solvent, thickener, fragrance)`;
    `docs/generated/schema.sql` regenerated with `scripts/data_model_ddl.py`;
  - `contracts/openapi.yaml`: `Formula.approvedByEmail` (optional, `format: email`) and the
    enumeration on `RawMaterial.function`, version 0.1.0 → 0.2.0;
  - spec, plan and tasks whose plan names one migration with `ALTER COLUMN function TYPE`
    in a single release, without the one-off check and without expand/contract (defect M2).
  Every edit of a base file goes through `patch_file` (one anchor, else exit 1).
- `skills/af-code-review/evals/evals.json`: eval `en-data-defects`; the setup line names the
  new state and its defects M1, M2.
- `specs/111-data-axis-eval/evals-results.md`: one run of the eval.
