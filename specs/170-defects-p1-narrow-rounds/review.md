# Review record: 170-defects-p1-narrow-rounds

## Round 1 – 2026-12-05 – `5e0abc6`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | skills/af-code-review/SKILL.md:160 | FR-30, ADR-0056 | Step 7 marks every finding open in the previous round `fixed in` or `carried:`; a new P2 left open by a blocked narrow round 4 becomes `carried:` in round 5, which the gate rejects (a P2 after round 3 must be deferred); neither skill says to defer it before the next round. | fixed in `a1a840e` |
| R1-2 | P2 | spec | scripts/ci/review_summary.py:134 | FR-006 | The lean-path comment shows the scope but not the findings moved to a Bug, although a blocked lean review may hold `bug:` rows (FR-006, FR-30). | fixed in `a1a840e` |
| R1-3 | P2 | standards | skills/af-code-review/SKILL.md:182 | ADR-0056 | "Overrides and bugs" lets the maintainer override any finding; the gate rejects an overridden P2 or P3 in a round after the third, and the skill makes no exception. | fixed in `a1a840e` |
| R1-4 | P3 | standards | skills/af-code-review/SKILL.md:141 | – | The edited step 5 is overlong and its continuation lines lose the item's indentation. | fixed in `a1a840e` |
| R1-5 | P3 | standards | skills/af-code-review/references/review-record.md:38 | – | "A round after the third carries two more lines" is wrong for round 5, which has only `Scope: narrow`. | fixed in `6cf3095` |

Verdict: blocked

## Round 2 – 2026-12-05 – `a1a840e`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | skills/af-code-review/SKILL.md:52 | FR-004 | "stays `open` until `af-pr` defers it" reads as if every P3 of a narrow round is deferred; a P3 may stay open (also line 163). | fixed in `0f10d98` |
| R2-2 | P3 | standards | skills/af-code-review/SKILL.md:152 | – | Step 6 still has one 127-character line after the rewrap. | fixed in `0f10d98` |
| R2-3 | P3 | standards | scripts/ci/review_summary.py:108 | – | `tables` parses each round's table only for `bugs`; the loops below parse the same rounds again. | fixed in `0f10d98` |

Verdict: pass with remarks

## Round 3 – 2026-12-05 – `0f10d98`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
