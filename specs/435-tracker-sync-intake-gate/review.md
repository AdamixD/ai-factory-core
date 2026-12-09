# Review record: 435-tracker-sync-intake-gate

## Round 1 – 2026-12-09 – `e347401`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/tracker_sync.py:1911 | FR-008, Clarifications ("not this product") | The release's Jira comment gives no reason ("the reason is in that issue"); FR-008 and the clarification require the comment with the reason, and the tests check only "not this product". | open |
| R1-2 | P1 | spec | scripts/tracker_sync.py:1809 | AC US1/5, FR-012 | A dry-run does not list every write of an intake: the label `intake` when missing, and after the planned issue the registration, the remote link, the Jira label edit and the transition. | open |
| R1-3 | P1 | spec | skills/af-intake/evals/evals.json:83 | AC US3/5, FR-009 | No eval covers the refusal for a person without write access, nor the handed-over case where an issue `From #N` exists. | open |
| R1-4 | P1 | spec | specs/435-tracker-sync-intake-gate/spec.md:358 | III, CR-018 | The spec cites FR-50 and FR-52 as current (Input, priorities, Sources "accepted"/"implemented"); both are deprecated for FR-53 and FR-55. | open |
| R1-5 | P1 | standards | scripts/tracker_sync.py:914 | FR-010 | No test covers `From <other owner>/<repo>#N`, which must give no link. | open |
| R1-6 | P2 | spec | docs/adr/ADR-0083-the-platforms-technical-labels-are-intake-wrong-product-and-outside-repo-without-a-prefix-and-the-same-in-jira-and-github.md:2 | AGENTS.md (ADR status) | The acceptance of ADR-0083, CR-018, FR-53 and FR-55 has no record of the maintainer's own words. | open |
| R1-7 | P2 | spec | docs/roadmap.md:47 | II, VII | The US-37 note, the spec's Sources and the plan still call ADR-0083, CR-018, FR-53 and FR-55 proposed. | open |
| R1-8 | P2 | spec | specs/435-tracker-sync-intake-gate/tasks.md:10 | tasks.md | No task is marked done although the change delivers them. | open |
| R1-9 | P2 | spec | scripts/tracker_sync.py:1113 | FR-003 | FR-003 says attachments are listed "by name only"; the code, the plan and docs list name and size. | open |
| R1-10 | P2 | spec | scripts/tests/test_tracker_sync_intake.py:458 | AC US5/2 | No test covers `From #N` where #N is an intake issue whose ticket is not registered. | open |
| R1-11 | P2 | standards | scripts/tracker_sync.py:743 | – | No test drives a 401/403 from GitHub: the stop of the run with the `issues: write` message is unchecked. | open |
| R1-12 | P2 | standards | scripts/tracker_sync.py:1748 | – | `_known_labels` drops a failed read of the account's property keys or of a register silently, so wrong "matches no repository" warnings follow without a word on the cause. | open |
| R1-13 | P3 | spec | scripts/tracker_sync.py:1454 | FR-012 | The report fact counts intake Refs as Bug issues. | open |
| R1-14 | P3 | spec | docs/requirements/changes.md:32 | plan "Rename" | CR-018's Impact, the plan and T017 name files that never named the label (`factory_status.py`, `check_sources.py`, the roadmap reference, the template, `AGENTS.md`). | open |
| R1-15 | P3 | standards | scripts/tracker_sync.py:1869 | – | The marker pattern is built twice; `github` is optional in `Projection` but used without a check; `_size` has an unreachable return; the `_release` docstring opens with four quotes. | open |
| R1-16 | P3 | standards | scripts/tests/test_tracker_sync_intake.py:478 | – | `LabelRenamed` stands after the `__main__` block and uses `__import__("re")`. | open |

Verdict: blocked
