# Review record: 140-invariant-vectors

## Round 1 – 2026-12-04 – `ddc398a`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/140-invariant-vectors/tasks.md:12 | FR-010, I | T008 is done and names a new `af-derive-model` eval `en-derive-vectors` (also plan §6 and the Clarification), but the range extends `en-derive-ui` instead; the documents and the evals disagree. | fixed in `fae23c0` |
| R1-2 | P2 | standards | stacks/react/template/src/domain/invariants.test.ts:23 | – | The product's runner composes `formatFailures`, `parityFailures` and `caseFailure` itself with a different skip rule instead of `vectorFailures`, so the proof in `vectors.test.ts` covers a path the runner never runs. | fixed in `fae23c0` |
| R1-3 | P2 | spec | specs/140-invariant-vectors/spec.md:284 | FR-003 | The Assumption names a pinned YAML parser and the Edge Case fails only a value that "is not a list", while the plan and the check read `x-invariants` by line and require the one-line flow form. | fixed in `fae23c0` |
| R1-4 | P2 | spec | specs/140-invariant-vectors/evals-results.md:22 | FR-010, SC-001 | `en-build-story` is graded 7/7 but has 8 expectations; the axe expectation has no evidence. | fixed in `fae23c0` |
| R1-5 | P3 | standards | stacks/react/template/src/test/vectors.test.ts:56 | – | The test of an error code on a valid case and a message as a code asserts only a non-empty result, so it passes when only one defect is caught. | fixed in `fae23c0` |
| R1-6 | P3 | standards | scripts/ci/check_vectors.py:54 | – | `load` declares `dict[str, dict]` although a parsed file can be any JSON value. | fixed in `fae23c0` |
| R1-7 | P3 | spec | docs/tech.md:20 | II | The "Product skills" row does not cite FR-29 for `af-prototype` and `af-derive-model`. | fixed in `fae23c0` |

Verdict: blocked

## Round 2 – 2026-12-04 – `fae23c0`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | specs/140-invariant-vectors/evals-results.md:22 | FR-010 | The en-build-story evidence counts 318 tests with 15 vector cases, from the per-case runner of `1499edf`; the runner now reports every vector in one aggregate test, and the record does not say the count predates that change. | open |

Verdict: pass with remarks
