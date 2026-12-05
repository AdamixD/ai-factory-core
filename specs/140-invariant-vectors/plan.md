# Implementation Plan: Invariant vectors from the prototype (P1) to the backend (P4)

**Branch**: `feat/140-invariant-vectors` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

## Summary

ADR-0016's invariant vectors as a shared canon (ADR-0047): the format's JSON Schema and a
language-independent check in the common layer, a registry and a vitest runner in the `react`
template, and the stage skills `af-prototype` (P1) and `af-derive-model` (P3) that write,
complete and map the vectors. The check and its tests first, then the template, the skills,
the fixtures and evals, CI and the documents. New FR-29 (`proposed`).

## Technical Context

- `scripts/ci/check_vectors.py`: Python 3.10+ standard library, a managed file run with plain `python3` in products, like `check_contract.py`. It
  validates the files with the pinned `check-jsonschema==0.39.0` (2026-10-26) through
  `uvx`, only when vector files exist; `AF_JSONSCHEMA_VALIDATOR` overrides the command for
  tests (the pattern of `AF_OPENAPI_VALIDATOR`). It reads `x-invariants` from
  `contracts/openapi.yaml` without a YAML parser: the contract rule requires the flow form on
  one line (`x-invariants: [share, share-limit]`), and any other form is an error.
- Schema: JSON Schema 2020-12; core source `stacks/common/managed/invariant-vectors.schema.json`,
  product path `.factory/schemas/invariant-vectors.schema.json` (managed, ADR-0024).
- `react` template: `ajv@8.20.0` (MIT, 2026-04-24) as a dev dependency; the runner loads the
  vector files and the schema with Vite's `import.meta.glob` (eager), so it lives in `src/`
  under the app's `tsconfig`, needs no Node types and resolves `@/` aliases. Verified on
  2026-12-04 with vitest 5.1.2: a glob of `../../tests/vectors/*.json` outside the Vite root
  loads in the jsdom environment.
- Zod 4.6.7: built-in checks carry no custom parameters, only `refine` issues carry `params`.
  The registry helper therefore maps an issue to an error code by `issue.params.code` (for a
  `refine`) or by a per-entry map from the Zod issue code (`too_small`, `too_big`,
  `invalid_format`, …) to the domain code; an unmapped issue is a runner failure, never a
  silent pass. The helper only translates; the rule stays in the schema the app uses.
- Evals run in fresh fixture products (subagents), graded by the expectations,
  `check_vectors.py` and `npm test`.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. `docs/` is the living state | Pass – `docs/tech.md`, `docs/structure.md`, the product docs templates, the `react` sections, GLOSSARY and the register change in this pull request |
| III. Stable identifiers | Pass – FR-29 appended as `proposed`; FR-15 and FR-28 unchanged |
| IV. No fork of Spec Kit | Pass – nothing under `.specify/` changes |
| V. One source, two agents | Pass – skills edited in `skills/`; `factory_sync --check` stays clean (product skills have no core copy) |
| VI. Guardrails are checks | Pass – the format, the traceability and the contract parity are enforced by `check_vectors.py` in CI and by the runner in `npm test` |
| VII. Decisions | Pass – ADR-0016, ADR-0047, ADR-0051 accepted; feature decisions in Clarifications; no new ADR |
| VIII. English | Pass; Polish only in eval prompts |

## Design

1. **Format** `stacks/common/managed/invariant-vectors.schema.json` (2020-12):
   - object, no other keys than `$schema`, `invariant`, `description`, `rules`, `cases`;
   - `invariant`: kebab-case `^[a-z0-9]+(-[a-z0-9]+)*$`;
   - `rules`: unique, at least one, `^(BR|FR)-[0-9]{2,}$`;
   - `cases`: at least one valid and one invalid case (`allOf` of two `contains`); a case
     has `name` (non-empty), `input` (any JSON value), `valid` (boolean) and `errorCode`
     (kebab-case), required when `valid` is false and forbidden when it is true
     (`if`/`then`/`else`).
2. **Check** `scripts/ci/check_vectors.py` (managed):
   - no `tests/vectors/*.json`: pass with "no vectors", unless the contract names an
     invariant (then that name has no file);
   - errors, each naming the file: JSON that does not parse; schema errors (the validator's
     output); `invariant` differs from the file name; a duplicate case name; a `rules` ID
     not defined (`BR-NN` as a row of `docs/domain-model.md`; `FR-NN` as a row of
     `docs/requirements/requirements.md` whose status is not `deprecated`);
   - with `contracts/openapi.yaml`: every `x-invariants` value is a flow list of kebab-case
     names on one line; every name has a file; every file is named at least once;
   - the validator is missing: error with the install hint (as `check_contract.py`);
   - exit 0 / 1; standard library only.
   - Tests `scripts/tests/test_check_vectors.py`: one per error, a clean product with and
     without a contract, no vectors; a fake validator through the override; one test with
     the real validator when `uvx` exists (as `test_check_contract.py`).
3. **Common layer**: `stacks/common/stack.yaml` manages the schema and the check;
   `stacks/common/template/tests/vectors/README.md` (format, one condition per invalid
   case, decimals as strings, error codes, which stage writes, completes and passes them,
   how to run the check); `stacks/common/managed/ci.yml`: a step in the `Contract` job.
   Nothing in `stacks/common/` names a stack package.
4. **`react` template**:
   - `src/domain/invariants.ts`: types `CheckResult`, `Check`, the empty registry
     `invariants`, and `zodCheck(schema, codes)` that runs `safeParse` and turns the first
     issue into `{valid: false, errorCode}` by `params.code` or the map, throwing on an
     unmapped issue.
   - `src/test/vectors.ts`: `vectorFailures({files, schema, registry})` returns the failures
     (schema error, file name ≠ invariant, duplicate case, file without entry, entry without
     file, wrong `valid`, wrong `errorCode`, a check that throws), each naming file, case and
     expected versus actual.
   - `src/domain/invariants.test.ts`: the real run over `../../../tests/vectors/*.json` and
     the managed schema, one test per case plus one for format and parity; passes with zero
     files; fails with a clear message when the schema is missing.
   - `src/test/vectors.test.ts`: fixtures inline (a correct file, a wrong `valid`, a wrong
     `errorCode`, a malformed file, a file without an entry, an entry without a file, zero
     files) and `zodCheck` on a sample schema (custom code, mapped code, unmapped issue).
   - `package.json` and `package-lock.json`: `ajv` dev dependency (license check passes).
   - `sections/structure.md`, `sections/tech.md`: registry, runner, decimals as strings.
5. **Skills**:
   - `af-prototype` `SKILL.md` step 2–3 and `references/build.md`: layer rows "Invariant
     vectors" (`tests/vectors/<invariant>.json`) and "Registry" (`src/domain/invariants.ts`);
     rules: a vector per business rule in `src/domain/`, cases only in the vector, one
     condition per invalid case, error codes not messages, registry entries only wrap the
     domain export the app uses (with `zodCheck`), fixed-precision decimals as strings with
     a pattern and conversion at the UI edge (ADR-0051); `check_vectors.py` among the checks.
   - `af-derive-model` `SKILL.md` derive steps (read vectors; complete; write the contract with
     `x-invariants`; validate with `check_vectors.py`; compare decimals and codes with the
     prototype) and change mode (keep vectors and `x-invariants` in step); the data-flow
     sketch names `tests/vectors/`; `references/contract-rules.md`: "Decimals" as a string
     with a `pattern` (ADR-0051), "Invariants" (`x-invariants` in flow form) and "Errors"
     (`errors[].code` = the vector's `errorCode`).
6. **Fixtures and evals**:
   - `af-roadmap` fixture: docstring names the deliberate P3 gap (no vectors, shares as
     numbers); no code change needed (the p3 product gets the empty registry from the
     template).
   - `af-prototype` `en-build-story`: expectations for the vector of the maximum
     concentration, its registry entry, the decimal as a string, `check_vectors.py`.
     New `pl-rule-without-vector` (state p2: "add the rule that a raw material's maximum
     concentration is greater than 0" → vector, registry entry, cases moved out of tests).
   - `af-derive-model` `en-derive-ui` extended (state p3; the Clarification's P3 case: its
     prompt is the derivation itself and never mentions vectors, so a new case would repeat
     the same run): vectors for BR-01 and BR-02 and the
     share range, registry entries, `x-invariants` on the contract, share as a string with a
     pattern, `errors[].code`, `check_vectors.py` passes, BR-03/BR-04 reported as not input
     rules or given vectors with a reason.
   - Results: `evals-results.md`.
7. **CI**: core `ci.yml` Init smoke checks the managed schema, the README, the check and the
   `Contract` step in a fresh product and runs `check_vectors.py`; the template smoke runs the
   runner through `npm test`. Unit tests run in the existing `Sources` job.
8. **Documents**: FR-29 (done in specify); `docs/tech.md` (checks, managed files, the `react`
   package), `docs/structure.md` (product layout), the common template's `docs/structure.md`,
   `docs/tech.md` and `AGENTS.md` where they list checks or layout; GLOSSARY "invariant
   vector".

## Risks

- `check-jsonschema` runs through `uvx`, which needs the network the first time; products
  already need it for the `Contract` job. Without vectors the check needs no validator.
- The flow-form rule for `x-invariants` is stricter than YAML; the contract rules say so and
  the check names the line.
- The template smoke is the longest CI job; one push after all local checks pass.
- Evals cost agent runs: only new and changed cases, each run once.
