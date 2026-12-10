# Review record: 465-neutral-skills

## Round 1 – 2026-12-10 – `d3306781`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/465-neutral-skills/tasks.md:23 | AC US2/1, AC US3/1, AC US3/2 | AC US2/1, AC US3/1 and AC US3/2 have no test and no recorded check; T008 claims the SC-001 search without its command or result. | fixed in `1bb803f0` |
| R1-2 | P2 | spec | skills/af-code-review/SKILL.md:169 | AC US1/2 | The skill does not map the run mode to the `Reviewers:` value: agents started (in parallel or not) → `subagent`, the lead reviewing itself → `sequential`. | fixed in `1bb803f0` |
| R1-3 | P2 | spec | skills/af-code-review/SKILL.md:157 | ADR-0091 | ADR-0091 asks a skill that starts background workers to say that an unapproved command stops them; step 5 does not. | fixed in `1bb803f0` |
| R1-4 | P2 | spec | docs/roadmap.md:56 | II | The T-65 row lists "`Agent` allowed in agent sources", which the reviewed range gives to US-42 and does not deliver. | fixed in `1bb803f0` |

Verdict: blocked

## Round 2 – 2026-12-10 – `1bb803f0`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | docs/tech.md:255 | ADR-0091 | The sentence calls every listed agent tool a Claude name that Copilot accepts as an alias; for `Agent` the Copilot target maps it to `agent` instead (US-42). | fixed in `594bb933` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `96682f9f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | docs/tech.md:256 | – | "`Agent` … which the Copilot target maps to `agent`" reads as present behaviour, but the Copilot target is planned (US-42). | deferred: #474 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `15242695`

Kind: technical – ci: CI `Generated files` and `Sources` failed on line breaks a generator test and the citation test rely on (`In a tool` / `without generated rules`, `core ADR-0091` on one line).

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-10 – `c77b54a9`

Kind: technical – ci: after the merge train's merge of `develop`, CI `Spec artefacts` failed: the spec's Sources need a `**Jira**:` line (core FR-57, #470).

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
