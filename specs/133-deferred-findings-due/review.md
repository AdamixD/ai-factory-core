# Review record: 133-deferred-findings-due

## Round 1 – 2026-12-04 – `1880880`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/133-deferred-findings-due/evals-results.md:14 | FR-008, SC-002 | `pl-gate-deferred-refusal` is recorded at 5/6 (the reply does not say that a move to another deferred-findings issue does not count) while FR-008 and SC-002 require every expectation to pass and T013 is checked. | fixed in `7d5c96f` |
| R1-2 | P1 | spec | skills/af-roadmap/evals/evals.json:143 | AC US2/3 | Scenario US2/3 (a finding moved to another deferred-findings issue is not resolved) has no test or eval state. | fixed in `3d78882` |
| R1-3 | P1 | spec | skills/af-pr/evals/evals.json:93 | AC US3/2 | Scenario US3/2 (a story issue without a parent gives a deferred-findings issue without a parent) has no eval or recorded check. | fixed in `3d78882` |
| R1-4 | P1 | spec | docs/tech.md:516 | FR-007, II | `docs/tech.md` describes the router's counts and `af-pr`'s deferral but not `open_deferred`, the gate `deferred-findings` or the parent epic. | fixed in `3d78882` |
| R1-5 | P2 | spec | docs/GLOSSARY.md:29 | II | The glossary's "gate" lists the blocks new work, specify, pull request and merge, not `stage`. | fixed in `3d78882` |
| R1-6 | P2 | spec | scripts/factory_status.py:241 | FR-002 | FR-002 names a quoted-phrase search; the code, `status.md`, `af-roadmap` and the tests use unquoted words with `in:title`. | fixed in `3d78882` |
| R1-7 | P2 | spec | scripts/factory_status.py:329 | FR-001 | On the timeout and JSON-error paths after the issue list was read, `available` is false but `open_deferred` keeps its count and the gate still fires; untested. | fixed in `3d78882` |
| R1-8 | P3 | standards | skills/af-roadmap/evals/fixture/fixture.py:388 | – | `add_deferred_findings` has an unused `number` parameter and return value. | fixed in `3d78882` |
| R1-9 | P3 | standards | skills/af-factory/SKILL.md:28 | – | The edited line of step 3 was not re-wrapped (about 115 characters against 85). | fixed in `3d78882` |

Verdict: blocked

## Round 2 – 2026-12-04 – `7d5c96f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | specs/133-deferred-findings-due/spec.md:158 | – | SC-002 still says "the three evals" while FR-008, the plan and T013 name four. | fixed in `c251ec4` |
| R2-2 | P3 | standards | docs/tech.md:521 | – | The edited router paragraph was not re-wrapped (a 134-character line against 60–85). | fixed in `c251ec4` |
| R2-3 | P3 | standards | specs/133-deferred-findings-due/evals-results.md:3 | – | The inserted parenthesis makes the opening sentence hard to read, it still names only `b831274`, and the line is not wrapped. | fixed in `c251ec4` |
| R2-4 | P3 | standards | scripts/factory_status.py:388 | – | The `available` guards in `compute_gates` and `deferred_step` duplicate the resets in `read_github`. | fixed in `c251ec4` |

Verdict: pass with remarks

## Round 3 – 2026-12-04 – `c251ec4`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 4 – 2026-12-04 – `8da1406`

Escalated: Yes, round 4 and push

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
