# Review record: 424-tracker-sync-foundation

## Round 1 – 2026-12-09 – `bccff01`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/jira_openapi_pin.py:54 | AC US4/3, FR-013 | The refresh script has no test: nothing covers `extract()` (operations from `OPERATIONS`, path-level parameters, transitive `$ref`s, an operation missing upstream) or `--check` (equal → 0, differs → 1), so the claim that it rebuilds the extract is unverified. | fixed in `ce7bb4d` |
| R1-2 | P2 | spec | scripts/tests/test_tracker_sync.py:265 | SC-001 | SC-001 promises exactly one named gap per removed element, one test each, but removing `CREATE_ISSUES` gives several gaps (the create metadata, the permission, the 403 probe), a missing type gives two, and no test removes `read:jira-user`. | fixed in `ce7bb4d` |
| R1-3 | P2 | spec | scripts/tracker_sync.py:621 | FR-010 | Only `bootstrap` writes the job summary and honours `--json`; the overlay-off path and the `project`/`full` notice print plain text and write no summary. | fixed in `ce7bb4d` |
| R1-4 | P3 | standards | scripts/tracker_sync.py:301 | – | `_json` turns a body that is not JSON into `None` silently, so a 200 with a broken body reads as "cannot read … answered 200". | fixed in `ce7bb4d` |
| R1-5 | P3 | standards | scripts/tracker_sync.py:292 | – | `except (URLError, TimeoutError, OSError)` is redundant: both are `OSError`s. | fixed in `ce7bb4d` |
| R1-6 | P3 | standards | scripts/tracker_sync.py:562 | – | The read-scope fact is decided by searching other checks' gap texts for "lacks read:", and says "every read answered" even when a read failed with another status. | fixed in `ce7bb4d` |
| R1-7 | P3 | spec | scripts/tests/test_tracker_sync.py:382 | AC US2/1 | The copy of held-back writes into the report and its "Would …" lines in the text and Markdown are untested. | fixed in `ce7bb4d` |
| R1-8 | P3 | spec | stacks/common/managed/tracker-sync.yml:57 | AC US3/1 | The profile job prints `external-tracker: none` but not that the overlay is off, as the scenario says. | fixed in `ce7bb4d` |

Verdict: blocked

## Round 2 – 2026-12-09 – `ce7bb4d`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/tracker_sync.py:572 | – | No test checks the read-scope fact in either direction: present on a clean run, absent when a later read answers 401 (the fake stops at `token` or `project` before `scope_refused` matters). | fixed in `7e60955` |
| R2-2 | P3 | standards | scripts/tracker_sync.py:499 | – | `for … in BOT_TYPES.items() if by_name else ():` skips the loop awkwardly; an `else:` branch after the "lists no issue type" gap reads better. | fixed in `7e60955` |
| R2-3 | P3 | standards | scripts/tracker_sync.py:643 | – | `_summary` and `_notice` leave `env` untyped while the rest of the module has type hints. | fixed in `7e60955` |
| R2-4 | P3 | spec | stacks/common/managed/tracker-sync.yml:57 | AC US3/1 | No test checks the profile job's new overlay-off line. | fixed in `7e60955` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `d22d6db`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/tests/test_tracker_sync.py:349 | – | `test_read_scope_fact` binds a lambda to `facts` with `# noqa: E731`; a helper method beside `gaps` and `warnings` reads better and needs no suppression. | deferred: #426 |
| R3-2 | P3 | spec | specs/424-tracker-sync-foundation/tasks.md:55 | tasks.md T019 | T019 is done by `d22d6db` (US-35 `done` with `#424` in the roadmap) but still unchecked in tasks.md. | deferred: #426 |

Verdict: pass with remarks

## Round 4 – 2026-12-09 – `8a5595e`

Kind: technical – ci: CI `Sources` failed on Python 3.14 because the client left urllib HTTPError answers open, and the ResourceWarning on stderr broke three tests that expect an empty stderr.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
