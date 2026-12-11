# Review record: 449-jira-agent-side

## Round 1 – 2026-12-10 – `908147a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/factory_status.py:672 | FR-005, SC-001 | The tracker alarm is `next[1]`, after the proposed step; the router's SKILL.md lists the alarms bullet after the next step, and docs/tech.md says status names the alarms first in `next`. | fixed in `cdad04b` |
| R1-2 | P1 | standards | scripts/tests/test_tracker_read.py:122 | FR-57 | No test covers `JIRA_READ_USER` (Basic), the runbook's usual path. | fixed in `cdad04b` |
| R1-3 | P1 | standards | scripts/tests/test_tracker_read.py:232 | FR-57 | No test covers the keep rule of `clean_closed`: a key an open intake issue also holds keeps its cache. | fixed in `cdad04b` |
| R1-4 | P1 | spec | skills/af-intake/evals/evals.json:157 | AC US2/2, FR-007 | No eval covers the confirmed takeover (assignee replaced, comment). | fixed in `cdad04b` |
| R1-5 | P1 | spec | skills/af-intake/evals/evals.json | AC US2/5, AC US2/6 | No eval covers a hand-written intake issue (no claim, no fetch) or archiving an attachment from the cache in a product (nothing in core). | fixed in `cdad04b` |
| R1-6 | P1 | spec | skills/af-pr/evals/evals.json:185 | AC US3/1, AC US3/4 | No eval covers af-pr going on with an unchanged ticket, or making no comparison for a branch that is not an intake from Jira. | fixed in `cdad04b` |
| R1-7 | P1 | spec | speckit/presets/ai-factory-base/templates/spec-sources.md:4 | AC US6/5, FR-013 | No eval or recorded check that specify fills the `**Jira**` line from `From #N`. | fixed in `cdad04b` |
| R1-8 | P1 | spec | skills/af-roadmap/evals/evals.json:236 | AC US7/2 | No eval asserts that a row not from an intake gets no `From` line. | fixed in `cdad04b` |
| R1-9 | P2 | standards | scripts/tracker_read.py:400 | – | `json.loads` of `gh run view` and of the polling `gh run list` is unguarded: non-JSON output escapes as exit 1, read as "alarms". | fixed in `cdad04b` |
| R1-10 | P2 | standards | scripts/tests/test_af_intake.py:149 | – | `JiraIntakeInCore` comes after the `__main__` guard, so running the file directly skips it. | fixed in `cdad04b` |
| R1-11 | P2 | spec | scripts/factory_status.py:312 | FR-004 | FR-004 names `offline` among `github.tracker` reasons; the delivered key is `null` offline (as AC US1/4 and status.md say). | fixed in `cdad04b` |
| R1-12 | P2 | spec | docs/tech.md:25 | ADR-0026, II | The "Product skills" row still lists af-intake as a product skill; ADR-0026's table assigns it `kind:product`. | carried: R2-2 |
| R1-13 | P3 | standards | scripts/tracker_read.py:175 | – | Six private helpers of tracker_sync.py are used from another managed script without a note. | fixed in `cdad04b` |
| R1-14 | P3 | standards | scripts/ci/check_spec_artifacts.py:63 | – | `jira_project` fails open on `ImportError` and inserts `scripts/` into `sys.path` on every call. | fixed in `cdad04b` |
| R1-15 | P3 | spec | specs/449-jira-agent-side/tasks.md:64 | tasks.md | T023 and T027 name test files other than the ones that hold the tests. | fixed in `cdad04b` |
| R1-16 | P3 | spec | scripts/tracker_read.py:364 | plan.md | A `bootstrap` report's gaps count as alarms; the plan does not say so. | fixed in `cdad04b` |

Verdict: blocked

## Round 2 – 2026-12-10 – `cdad04b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | scripts/ci/check_spec_artifacts.py:114 | FR-57 | The regex reader of `jira.project` differs from the profile rules: a comment line inside the `jira:` block, which the bot's rules skip, makes CI `Spec artefacts` fail every new spec on a valid profile. | fixed in `b6e4df3` |
| R2-2 | P2 | spec | docs/adr/ADR-0026-skills-selected-per-repository-profile.md:45 | ADR-0026 | ADR-0026's assignment still gives af-intake `kind:product`; no ADR records that it now serves core too. | overridden: ADR-0026 ustala mechanizm (metadata.scope), lista to przykład stanu z tamtej chwili; zmianę zakresu zapisują FR-57, spec 449 i docs/tech.md. |
| R2-3 | P2 | spec | specs/449-jira-agent-side/plan.md:95 | FR-012 | The plan and docs/tech.md describe the old reader (parsed with the bot's rules, no problem for a profile that does not parse); the rule now has its own reader and fails closed. | fixed in `b6e4df3` |
| R2-4 | P3 | standards | scripts/tracker_read.py:459 | – | The non-JSON guard of the polling `gh run list` in `check` has no test. | fixed in `b6e4df3` |

Verdict: blocked

## Round 3 – 2026-12-10 – `b6e4df3`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | spec | specs/449-jira-agent-side/spec.md:409 | III | The Sources row for FR-57 and CR-020 says "(proposed)" and plan.md:53 "proposed until the maintainer accepts them"; both rows are `accepted`. | deferred: #457 |

Verdict: pass with remarks


## Round 4 – 2026-12-10 – `ccb1cf0`

Kind: technical – ci: CI `Roadmap` failed because the pull request closes #449 while US-38 was in-progress; the row is set done, FR-57, its only item ended, implemented (core ADR-0076), and the last task T028 checked.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-10 – `8f80726`

Kind: technical – ci: the `Init smoke` step "The product reports its state for the router" expected a `github` object without the key `tracker` this branch adds (`null` offline).

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
