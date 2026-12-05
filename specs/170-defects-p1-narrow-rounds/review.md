# Review record: 170-defects-p1-narrow-rounds

## Round 1 – 2026-12-05 – `5e0abc6`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | skills/af-code-review/SKILL.md:160 | FR-30, ADR-0056 | Step 7 marks every finding open in the previous round `fixed in` or `carried:`; a new P2 left open by a blocked narrow round 4 becomes `carried:` in round 5, which the gate rejects (a P2 after round 3 must be deferred); neither skill says to defer it before the next round. | open |
| R1-2 | P2 | spec | scripts/ci/review_summary.py:134 | FR-006 | The lean-path comment shows the scope but not the findings moved to a Bug, although a blocked lean review may hold `bug:` rows (FR-006, FR-30). | open |
| R1-3 | P2 | standards | skills/af-code-review/SKILL.md:182 | ADR-0056 | "Overrides and bugs" lets the maintainer override any finding; the gate rejects an overridden P2 or P3 in a round after the third, and the skill makes no exception. | open |
| R1-4 | P3 | standards | skills/af-code-review/SKILL.md:141 | – | The edited step 5 is overlong and its continuation lines lose the item's indentation. | open |
| R1-5 | P3 | standards | skills/af-code-review/references/review-record.md:38 | – | "A round after the third carries two more lines" is wrong for round 5, which has only `Scope: narrow`. | open |

Verdict: blocked
