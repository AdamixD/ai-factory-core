# Review record: 465-neutral-skills

## Round 1 – 2026-12-10 – `d3306781`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/465-neutral-skills/tasks.md:23 | AC US2/1, AC US3/1, AC US3/2 | AC US2/1, AC US3/1 and AC US3/2 have no test and no recorded check; T008 claims the SC-001 search without its command or result. | open |
| R1-2 | P2 | spec | skills/af-code-review/SKILL.md:169 | AC US1/2 | The skill does not map the run mode to the `Reviewers:` value: agents started (in parallel or not) → `subagent`, the lead reviewing itself → `sequential`. | open |
| R1-3 | P2 | spec | skills/af-code-review/SKILL.md:157 | ADR-0091 | ADR-0091 asks a skill that starts background workers to say that an unapproved command stops them; step 5 does not. | open |
| R1-4 | P2 | spec | docs/roadmap.md:56 | II | The T-65 row lists "`Agent` allowed in agent sources", which the reviewed range gives to US-42 and does not deliver. | open |

Verdict: blocked
