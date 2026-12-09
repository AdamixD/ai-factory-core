# Review record: 435-tracker-sync-intake-gate

## Round 1 – 2026-12-09 – `e347401`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/tracker_sync.py:1911 | FR-008, Clarifications ("not this product") | The release's Jira comment gives no reason ("the reason is in that issue"); FR-008 and the clarification require the comment with the reason, and the tests check only "not this product". | fixed in `30ccb4a` |
| R1-2 | P1 | spec | scripts/tracker_sync.py:1809 | AC US1/5, FR-012 | A dry-run does not list every write of an intake: the label `intake` when missing, and after the planned issue the registration, the remote link, the Jira label edit and the transition. | fixed in `30ccb4a` |
| R1-3 | P1 | spec | skills/af-intake/evals/evals.json:83 | AC US3/5, FR-009 | No eval covers the refusal for a person without write access, nor the handed-over case where an issue `From #N` exists. | fixed in `30ccb4a` |
| R1-4 | P1 | spec | specs/435-tracker-sync-intake-gate/spec.md:358 | III, CR-018 | The spec cites FR-50 and FR-52 as current (Input, priorities, Sources "accepted"/"implemented"); both are deprecated for FR-53 and FR-55. | fixed in `30ccb4a` |
| R1-5 | P1 | standards | scripts/tracker_sync.py:914 | FR-010 | No test covers `From <other owner>/<repo>#N`, which must give no link. | fixed in `30ccb4a` |
| R1-6 | P2 | spec | docs/adr/ADR-0083-the-platforms-technical-labels-are-intake-wrong-product-and-outside-repo-without-a-prefix-and-the-same-in-jira-and-github.md:2 | AGENTS.md (ADR status) | The acceptance of ADR-0083, CR-018, FR-53 and FR-55 has no record of the maintainer's own words. | fixed in `30ccb4a` |
| R1-7 | P2 | spec | docs/roadmap.md:47 | II, VII | The US-37 note, the spec's Sources and the plan still call ADR-0083, CR-018, FR-53 and FR-55 proposed. | fixed in `30ccb4a` |
| R1-8 | P2 | spec | specs/435-tracker-sync-intake-gate/tasks.md:10 | tasks.md | No task is marked done although the change delivers them. | fixed in `30ccb4a` |
| R1-9 | P2 | spec | scripts/tracker_sync.py:1113 | FR-003 | FR-003 says attachments are listed "by name only"; the code, the plan and docs list name and size. | fixed in `30ccb4a` |
| R1-10 | P2 | spec | scripts/tests/test_tracker_sync_intake.py:458 | AC US5/2 | No test covers `From #N` where #N is an intake issue whose ticket is not registered. | fixed in `30ccb4a` |
| R1-11 | P2 | standards | scripts/tracker_sync.py:743 | – | No test drives a 401/403 from GitHub: the stop of the run with the `issues: write` message is unchecked. | fixed in `30ccb4a` |
| R1-12 | P2 | standards | scripts/tracker_sync.py:1748 | – | `_known_labels` drops a failed read of the account's property keys or of a register silently, so wrong "matches no repository" warnings follow without a word on the cause. | fixed in `30ccb4a` |
| R1-13 | P3 | spec | scripts/tracker_sync.py:1454 | FR-012 | The report fact counts intake Refs as Bug issues. | fixed in `30ccb4a` |
| R1-14 | P3 | spec | docs/requirements/changes.md:32 | plan "Rename" | CR-018's Impact, the plan and T017 name files that never named the label (`factory_status.py`, `check_sources.py`, the roadmap reference, the template, `AGENTS.md`). | fixed in `30ccb4a` |
| R1-15 | P3 | standards | scripts/tracker_sync.py:1869 | – | The marker pattern is built twice; `github` is optional in `Projection` but used without a check; `_size` has an unreachable return; the `_release` docstring opens with four quotes. | fixed in `30ccb4a` |
| R1-16 | P3 | standards | scripts/tests/test_tracker_sync_intake.py:478 | – | `LabelRenamed` stands after the `__main__` block and uses `__import__("re")`. | fixed in `30ccb4a` |

Verdict: blocked

## Round 2 – 2026-12-09 – `30ccb4a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | standards | scripts/tracker_sync.py:1857 | FR-012, AC US1/5 | In a dry-run every intake gets the same placeholder Ref `<repo>#new`: a second ticket reuses the first one's `Desired` and register entry, and the label `intake` is planned once per ticket, so the plan differs from the real run; the test takes one ticket only. | fixed in `516fcc2` |
| R2-2 | P2 | standards | scripts/tracker_sync.py:1794 | – | The warning for a register that cannot be read has no test. | fixed in `516fcc2` |
| R2-3 | P2 | standards | scripts/tracker_sync.py:1946 | – | The cut of the "not this product" reason at 1000 characters and the final period have no test. | fixed in `516fcc2` |
| R2-4 | P3 | standards | scripts/tracker_sync.py:1858 | – | The placeholder is written two ways, and a dry-run's origin reads `intake issue #None`. | fixed in `516fcc2` |
| R2-5 | P3 | spec | docs/tech.md:867 | II | The intake gate's warnings in docs/tech.md do not mention the warnings for registers that cannot be read. | fixed in `516fcc2` |
| R2-6 | P3 | spec | specs/435-tracker-sync-intake-gate/spec.md:51 | CR-018 | "(FR-55, then FR-52)" reads as if FR-52 came after FR-55. | fixed in `516fcc2` |

Verdict: blocked

## Round 3 – 2026-12-09 – `516fcc2`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/tracker_sync.py:1796 | – | The register warning's wording for a failed read (`GET /user/properties answered <status>`) has no test; the fake lists only existing keys, and the test asserts only the common prefix. | deferred: #445 |

Verdict: pass with remarks
