# Review record: 106-work-item-types

## Round 1 – 2026-12-02 – `74d0dc9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/106-work-item-types/spec.md:109 | AC US2/4 | No eval or test covers a declined epic issue with the items created without `--parent`. | open |
| R1-2 | P1 | spec | specs/106-work-item-types/spec.md:125 | AC US3/3 | No eval or test covers an existing Bug issue retyped to Task (`issue edit <n> --type Task`) after triage finds a requirements change. | open |
| R1-3 | P1 | standards | scripts/factory_status.py:287 | FR-006 | The fallback for a `gh` without issue types (`open_bugs` null, no `issue view`) has no test; the unit stub ignores the requested `--json` fields. | open |
| R1-4 | P1 | standards | scripts/factory_status.py:400 | FR-006 | No test covers the issue gates in core: the type gate runs, the parent gate does not. | open |
| R1-5 | P2 | spec | specs/106-work-item-types/tasks.md:19 | AC US6/1 | The check of the forms' `type:` after the merge (ADR-0043 Confirmation) has no task or follow-up. | open |
| R1-6 | P2 | spec | skills/af-prototype/SKILL.md:43 | I | The `af-prototype` acceptance gate at P2 and the router's `af-prototype` step for a ready task at P2 are not in plan.md or tasks.md. | open |
| R1-7 | P2 | standards | scripts/factory_status.py:301 | – | A failed `gh issue view` is dropped silently: the issue gates are skipped and no `reason` says why. | open |
| R1-8 | P3 | spec | scripts/tests/test_check_roadmap.py | AC US1/4 | Only `T-1` of the scenario's invalid IDs is tested, not `B-01` and `US-1`. | open |
| R1-9 | P3 | spec | scripts/tests/test_factory_status.py | AC US4/3 | The `fix`/`hotfix` → Bug mapping has no direct test (the test uses `feat/` with a Bug). | open |
| R1-10 | P3 | standards | skills/af-roadmap/evals/fixture/fixture.py:177 | – | The row kind is computed twice, the second line overwriting the first. | open |
| R1-11 | P3 | standards | skills/af-roadmap/evals/fixture/gh_stub.py:122 | – | `issue view` parses the issue number inline instead of using `issue_number`. | open |
| R1-12 | P3 | standards | skills/af-roadmap/SKILL.md:82 | – | Edited lines not re-wrapped (also line 88 and `skills/af-prototype/SKILL.md:73`). | open |

Verdict: blocked
