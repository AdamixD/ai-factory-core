# Contract: execution record version 2 and its writer

Refines spec 238 `data-model.md` and ADR-0096 points 1–2 (ADR-0107).

## The file

```json
{
  "schema": "af-execution-record",
  "version": 2,
  "feature": "525-step-starts",
  "branch": "feat/525-step-starts",
  "base": "origin/develop",
  "head": "<40 hex>",
  "measured_at": "2026-12-10T21:00:00Z",
  "away_minutes": 15,
  "summary_version": 1,
  "tools": [{"tool": "claude-code", "status": "measured", "steps": {"specify": "…", "review": "…"}, "…": "…"}],
  "steps": [
    {"step": "specify", "at": "…Z", "source": "claude-code"},
    {"step": "clarify", "at": "…Z", "source": "claude-code"},
    {"step": "plan", "at": "…Z", "source": "commits"},
    {"step": "tasks", "at": "…Z", "source": "claude-code"},
    {"step": "analyze", "at": null, "source": null},
    {"step": "implement", "at": "…Z", "source": "claude-code"},
    {"step": "review", "at": "…Z", "source": "review.md"}
  ],
  "gaps": [{"tool": "commits", "field": "steps.analyze", "reason": "…"}]
}
```

## Validation (`record_rules.problems`, `execution_record.py check`)

- `schema` is `af-execution-record` and `version` is 1 or 2; otherwise one problem naming both.
- Version 1: `steps` lists the six steps in order; version 2: the seven.
- All other rules of version 1 hold unchanged for both.
- `check FILE` prints `ok (af-execution-record version <n>)`.

## The writer (`execution_record.py write`)

- Writes version 2 by the rules of `data-model.md`.
- Prints its `Usage:` line to stdout as before.
- Reads the `## Spec Kit steps` section of the feature's `review.md` and prints to stderr, after `wrote …`, the
  lines of `record_rules.step_report` (the gate's own wording, `contracts/step-gate.md`) each prefixed
  `execution_record: `: one per Spec Kit step not invoked and not overridden,
  `step <step> was not invoked (timed from <source> | not timed); invoke /speckit-<step> and write the record again, or record the maintainer's override in specs/<f>/review.md: '## Spec Kit steps' with '- <step>: overridden: <reason>' (FR-64, ADR-0107)`,
  then the problems of the section's lines (as CI words them), then one per unverified step (`step <step> is
  unverified: the records of <tools> show no Spec Kit invocations`) and one per override (`step <step>
  overridden: <reason>`). `af-pr` stops on the steps not invoked and the section's problems.
- Exit codes unchanged (0 written; 2 refused).

## Readers

- `factory_dashboard.py`: a valid version 1 or 2 record gives its steps (six or seven) with durations to the
  next known start, the last to the merge or the measurement; `dashboard.json` `usageStep.step` gains
  `review` (schema 2, additive).
- The application labels `source`: a tool → `session (<tool>)`; `commits` → `from commits, approximate`;
  `hook` → `feature hook, approximate`; `review.md` → `review record, approximate`; null → unknown.
