# Review record: 106-work-item-types

## Round 1 – 2026-12-02 – `74d0dc9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/106-work-item-types/spec.md:109 | AC US2/4 | No eval or test covers a declined epic issue with the items created without `--parent`. | fixed in `a534f52` |
| R1-2 | P1 | spec | specs/106-work-item-types/spec.md:125 | AC US3/3 | No eval or test covers an existing Bug issue retyped to Task (`issue edit <n> --type Task`) after triage finds a requirements change. | fixed in `a534f52` |
| R1-3 | P1 | standards | scripts/factory_status.py:287 | FR-006 | The fallback for a `gh` without issue types (`open_bugs` null, no `issue view`) has no test; the unit stub ignores the requested `--json` fields. | fixed in `a534f52` |
| R1-4 | P1 | standards | scripts/factory_status.py:400 | FR-006 | No test covers the issue gates in core: the type gate runs, the parent gate does not. | fixed in `a534f52` |
| R1-5 | P2 | spec | specs/106-work-item-types/tasks.md:19 | AC US6/1 | The check of the forms' `type:` after the merge (ADR-0043 Confirmation) has no task or follow-up. | fixed in `a534f52` |
| R1-6 | P2 | spec | skills/af-prototype/SKILL.md:43 | I | The `af-prototype` acceptance gate at P2 and the router's `af-prototype` step for a ready task at P2 are not in plan.md or tasks.md. | fixed in `a534f52` |
| R1-7 | P2 | standards | scripts/factory_status.py:301 | – | A failed `gh issue view` is dropped silently: the issue gates are skipped and no `reason` says why. | fixed in `a534f52` |
| R1-8 | P3 | spec | scripts/tests/test_check_roadmap.py | AC US1/4 | Only `T-1` of the scenario's invalid IDs is tested, not `B-01` and `US-1`. | fixed in `a534f52` |
| R1-9 | P3 | spec | scripts/tests/test_factory_status.py | AC US4/3 | The `fix`/`hotfix` → Bug mapping has no direct test (the test uses `feat/` with a Bug). | fixed in `a534f52` |
| R1-10 | P3 | standards | skills/af-roadmap/evals/fixture/fixture.py:177 | – | The row kind is computed twice, the second line overwriting the first. | fixed in `a534f52` |
| R1-11 | P3 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:122 | – | `issue view` parses the issue number inline instead of using `issue_number`. | fixed in `a534f52` |
| R1-12 | P3 | standards | skills/af-roadmap/SKILL.md:82 | – | Edited lines not re-wrapped (also line 88 and `skills/af-prototype/SKILL.md:73`). | fixed in `a534f52` |

Verdict: blocked

## Round 2 – 2026-12-02 – `73cf034`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | skills/af-factory/references/status.md:26 | AC US4/5 | The `github` row says `issue` is `null` only without a branch issue or when unavailable; it is also `null` when `gh` lists no issue types (available, no reason), as `test_gh_without_issue_types_counts_issues_only` asserts. | fixed in `29eed5e` |
| R2-2 | P3 | standards | skills/af-roadmap/SKILL.md:91 | – | Step 6 still breaks early before "stage, the gate and the next step."; join the two lines. | fixed in `29eed5e` |

Verdict: pass with remarks

## Round 3 – 2026-12-02 – `29eed5e`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
