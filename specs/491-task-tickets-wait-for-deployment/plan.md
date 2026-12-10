# Implementation Plan: Task tickets wait for deployment

**Branch**: `feat/491-task-tickets-wait-for-deployment` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/491-task-tickets-wait-for-deployment/spec.md`

## Summary

Change one branch of `compute()` in `scripts/tracker_sync.py` and the Epic pass after it
(ADR-0094):

- `of_issue()` gets the "Done with code" part as a helper of its own (`shipped(number)`: the last
  merged pull request into `develop` or `main` → Ready for Deployment, Done with the version, or
  Done before the first tag; `None` when there is none), used by `of_issue()` for a closed issue
  as today and by the `T-` row branch.
- A `T-` row `done`: `shipped(row.issue)` when the row has an issue in the fetched list and that
  gives a result; otherwise Done without code ("roadmap row done") as today. The issue's state is
  not read.
- An `E` row `done`: Done without code as today, then the Epic pass moves it to Ready for
  Deployment when one of its items is computed Ready for Deployment. The pass "every item Done →
  Done" is unchanged.
- The monotonic guard in the projection is unchanged; a ticket registered Done keeps Done and
  gets its fixVersion once the computed state is Done with a version (`_differs` compares `v`).

Tests in `scripts/tests/test_tracker_sync_projection.py` (class `States`): the two tests that pin
the old rule ("T row done is Done whatever its issue", "E row done is Done whatever its issue")
become the new cases, plus a Task without a merged pull request, a Task before the first tag, an
open release Task, an Epic waiting for an item, and a Task registered Done that stays Done and
gets its fixVersion. Docs: the projection bullet of `docs/tech.md`, the runbook's states section
with the transitional note, the roadmap row T-72 `done`.

Products: `scripts/tracker_sync.py` is managed (`stacks/common/stack.yaml`), so products get the
rule with their next sync. Not breaking under ADR-0074: no managed file goes, no profile key
changes, no check gets stricter; the Jira project needs no new state (`bootstrap` already
requires the 10 states for every type). The pull request carries a `Not breaking:` line.

## Technical Context

- Python 3, standard library only (the bot's rule, ADR-0078).
- Tests: `unittest` with the fake Jira, fake GitHub and the repository builder under
  `scripts/tests/`.
- No new GitHub or Jira call: the pull requests and issues are already fetched.

## Research

- `release.py prepare` sets the release Task's row `done` in the release-prep pull request
  (`chore/<N>-release-vX.Y.Z`, head names issue N) and closes the issue after the tag
  (`close_issues`), so an open issue with a `done` row is the normal state of a release Task
  between the two merges.
- On a minor release the same commit sets the epic's `E` row `done` (ADR-0076); its items are
  `done` rows whose pull requests are only on `develop` until the release merge.
- The monotonic guard (`entry.get("s") == DONE and item.state != DONE`) runs per Ref after
  `compute()`; it does not feed back into the Epic pass, so an Epic is computed from its items'
  computed states.

## Constitution Check

- I (spec-driven): full path, `specs/491-task-tickets-wait-for-deployment`, issue #491 – pass.
- II (`docs/` living state): `docs/tech.md`, the runbook and the roadmap in the same pull request –
  pass.
- III (stable IDs): T-72 and ADR-0094 from `next_id.py`; FR-49 unchanged – pass.
- IV (no fork of Spec Kit): nothing under `.specify/` except the ignored `feature.json` – pass.
- V (one source): `scripts/tracker_sync.py` stays the only source, managed into products – pass.
- VI (guardrails are checks): the rule is pinned by unit tests run by CI – pass.
- VII (decisions recorded): ADR-0094 (`proposed`), the spec's Clarifications, issue #491 – pass.
- VIII (English): every artefact in English – pass.

## Project Structure

### Documentation (this feature)

```text
specs/491-task-tickets-wait-for-deployment/
├── spec.md
├── plan.md
├── tasks.md
├── review.md        # af-code-review
└── checklists/requirements.md
```

### Source Code (repository root)

```text
scripts/tracker_sync.py                         # compute(): the T- and E row branches
scripts/tests/test_tracker_sync_projection.py   # class States
docs/tech.md                                    # "Projection: what it computes"
docs/runbooks/jira-overlay.md                   # states, transitional note
docs/adr/ADR-0094-…md, docs/adr/README.md       # the decision
docs/roadmap.md                                 # T-72
```

## Complexity Tracking

None.
