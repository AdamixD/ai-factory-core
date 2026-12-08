# Review record: 345-review-rules

## Round 1 – 2026-12-08 – `718ef4b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | skills/af-code-review/SKILL.md:106 | AC US3/1, AC US3/5 | Step 1 and the "Rounds" bullets (after round 3, escalation, narrow rounds) still count rounds by heading number: a CI fix after a passing round 3 makes the reviewer ask for an escalation, a review round after two technical rounds is called narrow, and review round 4 after a technical round 3 is not asked for, contradicting clarification D3. | open |
| R1-2 | P0 | spec | skills/af-code-review/SKILL.md:110 | ADR-0071 | Nothing restricts technical rounds to the full path: step 1, the "Technical rounds" bullet, step 7's lean summary, the Gotchas and af-pr's Gotchas apply them to the lean `Review:` line too, contradicting clarification D5 (lean counts every round). | open |
| R1-3 | P1 | spec | skills/af-code-review/SKILL.md:170 | ADR-0071 | The P2/P3 handling of steps 6 and 7 and af-pr step 6 applies only "after the third"; a P2 of a technical round before the last round would be carried or left open, which the check rejects (spec FR-004). | open |
| R1-4 | P1 | standards | scripts/tests/test_check_review_record.py:697 | ADR-0071 | No failing test for a merge with more than two parents, for a merge `git merge-tree` cannot re-merge, or for a `Kind:` line with an empty sentence (spec FR-002, FR-003, SC-002). | open |
| R1-5 | P1 | spec | docs/GLOSSARY.md:26 | II | "narrow round" is defined as a review round after the third, now false (technical rounds are narrow, the count is of review rounds); "technical round" and "resolved merge" have no entry. | open |
| R1-6 | P2 | spec | skills/af-factory/references/status.md:29 | II | The router's `covers_head` definition does not say that a resolved or edited merge after the round also makes it false. | open |
| R1-7 | P3 | standards | scripts/ci/check_review_record.py:480 | ADR-0071 | A P2 of a technical round is reported as "after round 3 … (ADR-0056)"; the message should follow the round's kind. | open |
| R1-8 | P3 | spec | specs/345-review-rules/tasks.md:3 | tasks.md | No task covers plan decision 9 (the router), and the plan's Project Structure leaves it out. | open |
| R1-9 | P3 | spec | specs/345-review-rules/plan.md:69 | plan.md | Design decisions are numbered 7, 9, 8. | open |

Verdict: blocked
