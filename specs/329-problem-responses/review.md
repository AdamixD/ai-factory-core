# Review record: 329-problem-responses

## Round 1 – 2026-12-08 – `36b5b83`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | stacks/fastapi/template/tests/rules/test_error_rules.py:131 | AC US2/2 | The constant test checks only the status at 400, not the same body and content type. | fixed in `bc429c2` |
| R1-2 | P2 | spec | specs/329-problem-responses/tasks.md:8 | I | All tasks are unchecked although T001–T009 are done. | fixed in `bc429c2` |
| R1-3 | P2 | spec | specs/329-problem-responses/spec.md:38 | Clarification P5 | The list of files existing products copy is recorded nowhere for the release notes. | fixed in `bc429c2` |
| R1-4 | P3 | spec | stacks/fastapi/sections/tech.md:18 | FR-008 | The "Body limit" row does not name US-26, whose server choice it binds. | fixed in `bc429c2` |
| R1-5 | P3 | spec | stacks/fastapi/sections/structure.md:8 | – | plan.md's Files list names neither `structure.md` nor the new "Body limit" row of `tech.md`. | fixed in `bc429c2` |
| R1-6 | P3 | standards | stacks/fastapi/template/tests/rules/test_error_rules.py:170 | – | `too_large` asserts the title twice (`problem()` already does). | fixed in `bc429c2` |
| R1-7 | P3 | standards | stacks/fastapi/template/tests/rules/test_error_rules.py:200 | – | The default-value assertion repeats the literal of `settings.py`. | fixed in `bc429c2` |

Verdict: pass with remarks

## Round 2 – 2026-12-08 – `bc429c2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
