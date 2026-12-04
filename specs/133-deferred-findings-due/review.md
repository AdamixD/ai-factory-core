# Review record: 133-deferred-findings-due

## Round 1 – 2026-12-04 – `1880880`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/133-deferred-findings-due/evals-results.md:14 | FR-008, SC-002 | `pl-gate-deferred-refusal` is recorded at 5/6 (the reply does not say that a move to another deferred-findings issue does not count) while FR-008 and SC-002 require every expectation to pass and T013 is checked. | open |
| R1-2 | P1 | spec | skills/af-roadmap/evals/evals.json:143 | AC US2/3 | Scenario US2/3 (a finding moved to another deferred-findings issue is not resolved) has no test or eval state. | open |
| R1-3 | P1 | spec | skills/af-pr/evals/evals.json:93 | AC US3/2 | Scenario US3/2 (a story issue without a parent gives a deferred-findings issue without a parent) has no eval or recorded check. | open |
| R1-4 | P1 | spec | docs/tech.md:516 | FR-007, II | `docs/tech.md` describes the router's counts and `af-pr`'s deferral but not `open_deferred`, the gate `deferred-findings` or the parent epic. | open |
| R1-5 | P2 | spec | docs/GLOSSARY.md:29 | II | The glossary's "gate" lists the blocks new work, specify, pull request and merge, not `stage`. | open |
| R1-6 | P2 | spec | scripts/factory_status.py:241 | FR-002 | FR-002 names a quoted-phrase search; the code, `status.md`, `af-roadmap` and the tests use unquoted words with `in:title`. | open |
| R1-7 | P2 | spec | scripts/factory_status.py:329 | FR-001 | On the timeout and JSON-error paths after the issue list was read, `available` is false but `open_deferred` keeps its count and the gate still fires; untested. | open |
| R1-8 | P3 | standards | skills/af-roadmap/evals/fixture/fixture.py:388 | – | `add_deferred_findings` has an unused `number` parameter and return value. | open |
| R1-9 | P3 | standards | skills/af-factory/SKILL.md:28 | – | The edited line of step 3 was not re-wrapped (about 115 characters against 85). | open |

Verdict: blocked
