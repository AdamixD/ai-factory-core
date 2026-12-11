# Review record: 624-jira-assignee

## Round 1 – 2026-12-11 – `0f1c7330`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | docs/tech.md:1022 | II | "Projection: what it writes" still lists the register keys, the examined Refs and the Environment (`JIRA_TOKEN`, `JIRA_USER`) without the assignee, `people` and `JIRA_PEOPLE`, contradicting the new "People" bullet. | open |
| R1-2 | P2 | spec | docs/runbooks/jira-overlay.md:216 | FR-008, FR-011 | `GET /user/search` needs the global permission Browse users and groups, without which every e-mail is "not found"; neither the runbook nor `bootstrap` names it, and the spec assumes `read:jira-user` is enough. | open |
| R1-3 | P2 | spec | scripts/tests/test_tracker_sync_people.py:262 | AC US3/2 | The bootstrap tests cover unknown, not assignable and malformed but not an ambiguous e-mail (two accounts). | open |
| R1-4 | P2 | standards | scripts/tracker_sync.py:286 | II | A login repeated with the same spelling is collapsed by `json.loads`, though the runbook and `docs/tech.md` say "a login twice" stops the run; untested. | open |
| R1-5 | P3 | standards | scripts/tracker_sync.py:11 | – | The docstrings say a map value is never stored, but an accountId value is stored in the register and in a dry run's `planned`; only e-mails are never stored. | open |
| R1-6 | P3 | standards | scripts/tracker_sync.py:904 | – | `except TrackerError as error` reuses the parameter name `error` of `_people_check`. | open |
| R1-7 | P3 | standards | scripts/tests/test_tracker_sync_people.py:247 | – | The helper `tracker_sync_ref` is misnamed, placed after its user and wrapped in a needless f-string; `Bootstrap.check` shadows `id`. | open |
| R1-8 | P3 | spec | specs/624-jira-assignee/contracts/jira-people.md | T007 | The contract's report texts differ from the bot's (`people: N mapped in JIRA_PEOPLE, M resolved from Jira this run`, the check's fact, separate unmapped and unresolved warnings). | open |
| R1-9 | P3 | spec | scripts/tracker_sync.py:282 | FR-001 | FR-001 turns the mirror off when the variable is "unset or empty", but `{}` turns it on with nobody mapped. | open |
| R1-10 | P3 | spec | docs/tech.md:946 | AGENTS.md | The `tracker-sync` heading, its "People" bullet and the runbook's "People" section do not cite ADR-0114. | open |
| R1-11 | P3 | spec | specs/624-jira-assignee/tasks.md:61 | T018 | T018 names `docs/requirements/requirements.md`, which changes only when CR-029 is accepted. | open |

Verdict: pass with remarks
