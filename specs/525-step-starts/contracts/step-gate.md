# Contract: the Spec Kit step gate of CI `Review record`

Adds to `scripts/ci/check_review_record.py` (FR-48, FR-64, ADR-0107). Applies to every spec directory a
pull request into `develop` adds (the full path); not to the lean path, not to a skipped pull request.

## Inputs (at the head)

- `specs/<feature>/usage.json` – the execution record (`contracts/execution-record-v2.md`).
- `specs/<feature>/review.md` – its optional `## Spec Kit steps` section (`data-model.md`).

## Problems (exit 1, `Review record: <problem>` on stderr)

| Condition | Message (shape) |
|---|---|
| no `usage.json` | `specs/<f>/usage.json: missing; write the execution record (af-pr step 6, FR-64)` |
| not JSON / invalid | `specs/<f>/usage.json: <first problem>; write the execution record again (af-pr step 6)` |
| a step not invoked, not overridden | `specs/<f>/usage.json: step <step> was not invoked (timed from <source> \| not timed); invoke /speckit-<step> and write the record again, or record the maintainer's override in specs/<f>/review.md: '## Spec Kit steps' with '- <step>: overridden: <reason>' (FR-64, ADR-0107)` |
| a malformed line in the section | `specs/<f>/review.md ## Spec Kit steps: line '<line>' is not '- <step>: overridden: <reason>'` |
| an unknown step | `… : <name> is not a Spec Kit step (specify, clarify, plan, tasks, analyze, implement)` |
| an empty reason | `… : <step>: override without a reason` |
| a duplicate | `… : <step> is overridden twice` |
| two sections | `specs/<f>/review.md: '## Spec Kit steps' appears <n> times` |

## Warnings and notes (exit unchanged)

- Unverified step: stdout `::warning title=Review record::specs/<f>/usage.json: step <step> is unverified: the records of <tools> show no Spec Kit invocations`.
- Override of a step not invoked: stdout `Review record: specs/<f>: step <step> overridden: <reason>`.
- Override of a step that is invoked or unverified: stdout `Review record: specs/<f>: step <step> is overridden but <invoked|unverified>; the line is not needed`.

The wording of the failures, warnings and notes is `record_rules.step_report` (and `step_overrides` for the
section's lines), shared with the writer.

## Order

The step gate runs after the round checks and adds its problems to theirs; a missing `review.md` still
reports only the missing review record.
