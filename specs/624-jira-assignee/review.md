# Review record: 624-jira-assignee

## Round 1 – 2026-12-11 – `0f1c7330`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | spec | docs/tech.md:1022 | II | "Projection: what it writes" still lists the register keys, the examined Refs and the Environment (`JIRA_TOKEN`, `JIRA_USER`) without the assignee, `people` and `JIRA_PEOPLE`, contradicting the new "People" bullet. | fixed in `471e7dc3` |
| R1-2 | P2 | spec | docs/runbooks/jira-overlay.md:216 | FR-008, FR-011 | `GET /user/search` needs the global permission Browse users and groups, without which every e-mail is "not found"; neither the runbook nor `bootstrap` names it, and the spec assumes `read:jira-user` is enough. | fixed in `471e7dc3` |
| R1-3 | P2 | spec | scripts/tests/test_tracker_sync_people.py:262 | AC US3/2 | The bootstrap tests cover unknown, not assignable and malformed but not an ambiguous e-mail (two accounts). | fixed in `471e7dc3` |
| R1-4 | P2 | standards | scripts/tracker_sync.py:286 | II | A login repeated with the same spelling is collapsed by `json.loads`, though the runbook and `docs/tech.md` say "a login twice" stops the run; untested. | fixed in `471e7dc3` |
| R1-5 | P3 | standards | scripts/tracker_sync.py:11 | – | The docstrings say a map value is never stored, but an accountId value is stored in the register and in a dry run's `planned`; only e-mails are never stored. | fixed in `471e7dc3` |
| R1-6 | P3 | standards | scripts/tracker_sync.py:904 | – | `except TrackerError as error` reuses the parameter name `error` of `_people_check`. | fixed in `471e7dc3` |
| R1-7 | P3 | standards | scripts/tests/test_tracker_sync_people.py:247 | – | The helper `tracker_sync_ref` is misnamed, placed after its user and wrapped in a needless f-string; `Bootstrap.check` shadows `id`. | fixed in `471e7dc3` |
| R1-8 | P3 | spec | specs/624-jira-assignee/contracts/jira-people.md | T007 | The contract's report texts differ from the bot's (`people: N mapped in JIRA_PEOPLE, M resolved from Jira this run`, the check's fact, separate unmapped and unresolved warnings). | fixed in `471e7dc3` |
| R1-9 | P3 | spec | scripts/tracker_sync.py:282 | FR-001 | FR-001 turns the mirror off when the variable is "unset or empty", but `{}` turns it on with nobody mapped. | fixed in `471e7dc3` |
| R1-10 | P3 | spec | docs/tech.md:946 | AGENTS.md | The `tracker-sync` heading, its "People" bullet and the runbook's "People" section do not cite ADR-0114. | fixed in `471e7dc3` |
| R1-11 | P3 | spec | specs/624-jira-assignee/tasks.md:61 | T018 | T018 names `docs/requirements/requirements.md`, which changes only when CR-029 is accepted. | fixed in `471e7dc3` |

Verdict: pass with remarks

## Round 2 – 2026-12-11 – `471e7dc3`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | docs/tech.md:953 | II | The `bootstrap` bullet lists the required permissions as "the 7 ordinary ones, and `ASSIGN_ISSUES` with the people map" without Browse users and groups (`USER_PICKER`), which the People bullet names. | deferred: #664 |
| R2-2 | P3 | standards | scripts/tracker_sync.py:822 | – | `USER_PICKER` is a global permission but joins the project permissions: the gap reads "the account lacks USER_PICKER in FIN" and the fact counts it among "N project permissions held", instead of naming Browse users and groups. | deferred: #664 |
| R2-3 | P3 | standards | scripts/tracker_sync.py:290 | – | The JSON-object check is indirect: the `object_pairs_hook` turns every object into a list, so `raw[0] != "{"` tells an object from an array without saying why. | deferred: #664 |

Verdict: pass with remarks
