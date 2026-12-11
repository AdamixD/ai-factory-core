# Review record: 564-review-rounds-without-technical

## Round 1 – 2026-12-11 – `a3e14c61`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | specs/564-review-rounds-without-technical/spec.md:23 | ADR-0097 | Accepted ADR-0097 decision 5 says "mean rounds from the last round's number" (the same words as spec 237); the spec cites ADR-0097 but does not say how that wording reads after ADR-0071, so the change can look like a departure from an accepted ADR. | fixed in `d20429ad` |
| R1-2 | P3 | spec | scripts/tests/test_factory_dashboard.py:699 | tasks.md T001 | The test asserts the window over three pull requests (`n` 3, `total` 7) and a technical-last record with headings 1–4 and two technical rounds, while T001 and AC US1/1–2 describe a window of the #553 pull request alone (`n` 1, `total` 4) and headings 1–3. | fixed in `d20429ad` |
| R1-3 | P3 | standards | scripts/tests/test_factory_dashboard.py:542 | – | The edit dropped the space in `STEP_TIMES = {`, now `STEP_TIMES ={`. | fixed in `d20429ad` |
| R1-4 | P3 | standards | docs/tech.md:1618 | – | The new sentence was joined to the next one on a 206-character line, where the paragraph wraps at about 100 characters. | fixed in `d20429ad` |

Verdict: pass with remarks

## Round 2 – 2026-12-11 – `d20429ad`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | specs/564-review-rounds-without-technical/spec.md:27 | – | The new ADR-0097 sentence is joined to the next one ("Round 1 can never be technical …") on a 156-character line, where the paragraph wraps at about 100 characters. | deferred: #580 |
| R2-2 | P3 | standards | specs/564-review-rounds-without-technical/tasks.md:41 | – | The reworded T001 joins the second-record clause on a 186-character line, where the bullet wrapped at about 110 characters. | deferred: #580 |

Verdict: pass with remarks
