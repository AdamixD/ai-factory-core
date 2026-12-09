# Review record: 447-invariant-vectors-gate3

## Round 1 – 2026-12-09 – `b9bf757`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | standards | .github/workflows/ci.yml:773 | – | `! grep -q 'note: zodCheck(' "$registry"` cannot fail the step: `bash -e` ignores a command whose status is inverted with `!`, so the line is a dead assertion that looks like a guard. | fixed in `ef1aaf8` |
| R1-2 | P2 | standards | stacks/react/template/src/test/vectors.ts:112 | – | Two branches of `plannedInvariants` and `resolve` have no test: the path-level `parameters` walk and the unescaping of `~1`/`~0` in a `$ref`; removing either leaves every test green. | fixed in `247c19d` |
| R1-3 | P3 | standards | docs/tech.md:515 | – | The added prose is not rewrapped (lines of 130–135 columns in a paragraph wrapped at about 95), and line 5 of `stacks/common/template/tests/vectors/README.md` has 172 columns. | fixed in `a3d47b9` |
| R1-4 | P3 | spec | stacks/react/template/src/domain/invariants.ts:11 | plan.md, tasks.md | The registry comment's example becomes the neutral `quantity` entry (FR-005), but neither the plan nor the tasks name this file. | fixed in `a3d47b9` |

Verdict: pass with remarks

## Round 2 – 2026-12-09 – `a3d47b9`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | standards | docs/tech.md:507 | – | The rewrap of R1-3 joined the first words of the paragraph to the heading line: `## Invariant vectors (…) A product's business rules travel`, so the heading renders with them and the paragraph starts mid-sentence. | fixed in `8e135e0` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `8e135e0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
