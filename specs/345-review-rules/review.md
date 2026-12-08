# Review record: 345-review-rules

## Round 1 – 2026-12-08 – `718ef4b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | skills/af-code-review/SKILL.md:106 | AC US3/1, AC US3/5 | Step 1 and the "Rounds" bullets (after round 3, escalation, narrow rounds) still count rounds by heading number: a CI fix after a passing round 3 makes the reviewer ask for an escalation, a review round after two technical rounds is called narrow, and review round 4 after a technical round 3 is not asked for, contradicting clarification D3. | fixed in `8f9e522` |
| R1-2 | P0 | spec | skills/af-code-review/SKILL.md:110 | ADR-0071 | Nothing restricts technical rounds to the full path: step 1, the "Technical rounds" bullet, step 7's lean summary, the Gotchas and af-pr's Gotchas apply them to the lean `Review:` line too, contradicting clarification D5 (lean counts every round). | fixed in `8f9e522` |
| R1-3 | P1 | spec | skills/af-code-review/SKILL.md:170 | ADR-0071 | The P2/P3 handling of steps 6 and 7 and af-pr step 6 applies only "after the third"; a P2 of a technical round before the last round would be carried or left open, which the check rejects (spec FR-004). | carried: R2-1 |
| R1-4 | P1 | standards | scripts/tests/test_check_review_record.py:697 | ADR-0071 | No failing test for a merge with more than two parents, for a merge `git merge-tree` cannot re-merge, or for a `Kind:` line with an empty sentence (spec FR-002, FR-003, SC-002). | fixed in `f468a31` |
| R1-5 | P1 | spec | docs/GLOSSARY.md:26 | II | "narrow round" is defined as a review round after the third, now false (technical rounds are narrow, the count is of review rounds); "technical round" and "resolved merge" have no entry. | fixed in `8f9e522` |
| R1-6 | P2 | spec | skills/af-factory/references/status.md:29 | II | The router's `covers_head` definition does not say that a resolved or edited merge after the round also makes it false. | fixed in `8f9e522` |
| R1-7 | P3 | standards | scripts/ci/check_review_record.py:480 | ADR-0071 | A P2 of a technical round is reported as "after round 3 … (ADR-0056)"; the message should follow the round's kind. | fixed in `f468a31` |
| R1-8 | P3 | spec | specs/345-review-rules/tasks.md:3 | tasks.md | No task covers plan decision 9 (the router), and the plan's Project Structure leaves it out. | fixed in `8f9e522` |
| R1-9 | P3 | spec | specs/345-review-rules/plan.md:69 | plan.md | Design decisions are numbered 7, 9, 8. | fixed in `8f9e522` |

Verdict: blocked

## Round 2 – 2026-12-08 – `8f9e522`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | skills/af-code-review/SKILL.md:52 | ADR-0071 | Still open from R1-3: the Status bullet ("a P2 or P3 of a round after the third") and step 8 ("after round 3 it only defers them") leave technical rounds out of the P2/P3 handling (spec FR-004). | fixed in `9da4bcd` |
| R2-2 | P3 | spec | docs/GLOSSARY.md:27 | ADR-0071 | "technical round" and "narrow round" call a technical round a review round, the term the skill reserves for the counted rounds. | fixed in `9da4bcd` |
| R2-3 | P3 | spec | skills/af-factory/references/status.md:30 | ADR-0071 | The merge clause of covers HEAD lacks "not on the base", unlike the gate and the router. | fixed in `9da4bcd` |
| R2-4 | P3 | spec | skills/af-code-review/SKILL.md:214 | ADR-0071 | Step 8 reminds of a third technical round's escalation only after review round 3. | fixed in `9da4bcd` |
| R2-5 | P3 | standards | scripts/ci/check_review_record.py:474 | – | The review-round escalation message calls `escalation_problem()` twice and string-replaces its output; a label parameter would be sturdier. | fixed in `9da4bcd` |
| R2-6 | P3 | standards | scripts/tests/test_check_review_record.py:754 | – | The re-merge test copies `run_check` to add a PATH entry instead of a parameter of `run_check`. | fixed in `9da4bcd` |

Verdict: blocked

## Round 3 – 2026-12-08 – `9da4bcd`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-08 – `3c36b63`

Escalated: Tak, rundy 4–5 dla #349 (Recommended)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-08 – `c9ac611`

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 6 – 2026-12-08 – `90c5c3a`

Escalated: Tak, runda 6 dla #349 (Recommended)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
