# Review record: 202-ci-skip-rules

## Round 1 – 2026-12-06 – `cba8d5a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | stacks/react/sections/tech.md:22 | II, FR-004 | The managed product workflow adds job `CI scope` and the rule-3 skip of `Web`, but the product's `docs/tech.md` section still says job `Web` runs the commands below, naming neither. | fixed in 470d05c |
| R1-2 | P2 | spec | specs/202-ci-skip-rules/plan.md:45 | ADR-0061 | Rules 4 and 6 in the product workflows are left as an untracked follow-up, while ADR-0061 applies the rules in the managed product workflows and T-08 covers them; products still run `Web` in full on the push to `develop`. | fixed in 470d05c |
| R1-3 | P2 | standards | scripts/tests/test_ci_scope.py:154 | ADR-0061 | No test guards that a pull request cannot widen its own skip: replacing the merge-base copy (ci.yml, react.yml) or the base-branch copy (review.yml) by the head's script passes every test. | fixed in 470d05c |
| R1-4 | P3 | spec | scripts/ci/ci_scope.py:170 | – | `decide_review` does not catch `OSError` (`gh` missing), so the step fails instead of running the check as the spec's edge case says. | fixed in 470d05c |
| R1-5 | P3 | spec | scripts/ci/ci_scope.py:123 | – | The rule-3 notice leaves out `.factory/` from the exclusions that `PRODUCT_NOT_DOCS`, AC US3/2 and docs/tech.md name. | fixed in 470d05c |
| R1-6 | P3 | standards | scripts/tests/test_ci_scope.py:243 | – | Two statements joined by `;` and a lambda assigned to a name; a small `def` reads better. | fixed in 470d05c |
| R1-7 | P3 | standards | .github/workflows/ci.yml:59 | – | Two blank lines after the `scope` job; every other job has one. | fixed in 470d05c |

Verdict: blocked

## Round 2 – 2026-12-06 – `470d05c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | docs/structure.md:89 | II | The entries of the managed `react.yml` and `review.yml` still name only rule 3 and "(review record, review comment)"; the delta added rule 4, the nightly run and rule 6 to them. | carried: R3-1 |
| R2-2 | P3 | standards | scripts/tests/test_ci_scope.py:210 | – | `BaseCopyDecides.repo` defines a nested `git` helper identical to the one in `Cli`; one module-level helper would remove the duplication. | carried: R3-2 |

Verdict: pass with remarks

## Round 3 – 2026-12-06 – `bbfcf51`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | docs/structure.md:89 | II | The entries of the managed `react.yml` and `review.yml` still name only rule 3 and "(review record, review comment)", not rule 4, the nightly run and rule 6. | open |
| R3-2 | P3 | standards | scripts/tests/test_ci_scope.py:212 | – | Two identical nested `git` helpers (lines 212 and 317); one module-level helper would remove the duplication. | open |
| R3-3 | P3 | standards | scripts/tests/test_ci_scope.py:105 | – | `test_listed_directories_exist` always skips `CHANGELOG.md`, also after the first release prep creates it; skip it only while it is missing. | open |

Verdict: pass with remarks
