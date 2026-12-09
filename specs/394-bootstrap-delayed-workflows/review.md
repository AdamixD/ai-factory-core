# Review record: 394-bootstrap-delayed-workflows

## Round 1 – 2026-12-09 – `a2b7cf9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/tests/test_bootstrap_runbook.py:34 | FR-003, AC US1/1 | No assertion covers what to do with a pull request without checks ("no checks", exit 4, push or reopen, run the train again), and of the ruled-out causes only the Actions events policy is checked. | fixed in `e4fd6b2` |
| R1-2 | P3 | spec | docs/tech.md:1173 | plan.md Design | The sentence puts the name advice in step 7; it is in step 2. | fixed in `e4fd6b2` |
| R1-3 | P3 | spec | stacks/common/template/docs/runbooks/bootstrap.md:28 | spec.md Input | "report-service run 2 did" reads as if the name takeover caused the delay; the report says it may play a part. | fixed in `e4fd6b2` |
| R1-4 | P3 | standards | stacks/common/template/docs/runbooks/bootstrap.md:28 | – | The template file names core's pilot repositories, which a product's maintainer does not know; the issue reference carries the evidence. | fixed in `e4fd6b2` |
| R1-5 | P3 | standards | docs/tech.md:1171 | – | The pilot run is spelled "run2" in `docs/tech.md` and "run 2" in the runbook. | fixed in `e4fd6b2` |
| R1-6 | P3 | standards | scripts/tests/test_bootstrap_runbook.py:22 | – | `step()` checks a missing step with a bare `assert`, which `python -O` removes. | fixed in `e4fd6b2` |
| R1-7 | P3 | standards | stacks/common/template/docs/runbooks/bootstrap.md:103 | – | "See whether they run yet" can refer to the policies named just before it. | fixed in `e4fd6b2` |

Verdict: blocked

## Round 2 – 2026-12-09 – `e4fd6b2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | stacks/common/template/docs/runbooks/bootstrap.md:100 | – | "all ruled out in the pilot" follows "two pilot repositories", so the reader cannot tell which pilot is meant. | fixed in `9f79319` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `9f79319`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
