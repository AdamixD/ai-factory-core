# Review record: 619-tracker-sync-push-relay

## Round 1 – 2026-12-11 – `fcec5656`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | docs/requirements/requirements.md:81 | II, FR-57 | FR-57 (implemented) says the session shows the alarms and warnings "of the latest finished `tracker-sync` run"; FR-007 and `read_report` now read the newest finished, not cancelled bot run among the latest 20, and neither the spec, the plan nor ADR-0110 cites FR-57 or says why its wording still holds. | fixed in `d68d9e62` |
| R1-2 | P2 | spec | skills/af-factory/references/status.md:31 | II | The router's reference still calls `github.tracker.run` "the latest finished `tracker-sync.yml` run" with the reason `no finished tracker-sync run`; the same stale wording is in `skills/af-factory/references/paths.md:24` and the docstring of `read_tracker` in `scripts/factory_status.py:522`. | fixed in `d68d9e62` |
| R1-3 | P2 | standards | stacks/common/managed/tracker-sync.yml:36 | – | Two comments of the managed workflow are now untrue: "Each run leaves its JSON report as the artifact" (relay runs leave none) and the relay's `actions: write   # the dispatch of this workflow on develop, nothing else` (a push to `main` dispatches on `main`); core's generated copy has the same text. | fixed in `d68d9e62` |
| R1-4 | P3 | spec | scripts/tracker_read.py:400 | – | The contract `contracts/tracker-read-report.md` fixes the reason as `(issues, schedule or workflow_dispatch, not cancelled)`; the code prints `(issues, schedule, workflow_dispatch, not cancelled)`. | fixed in `d68d9e62` |
| R1-5 | P3 | spec | scripts/tests/test_tracker_sync_workflow.py:213 | AC US2/2 | T006 and AC US2/2 name a dispatch that fails once and then succeeds (two calls, one pause); the test covers only two failures before a success. | fixed in `d68d9e62` |
| R1-6 | P3 | standards | scripts/tracker_read.py:510 | – | The `report` subcommand's help still says "the latest tracker-sync run's alarms and warnings". | fixed in `d68d9e62` |
| R1-7 | P3 | standards | stacks/common/managed/tracker-sync.yml:148 | – | The step name `Dispatch mode project (core ADR-0109, ADR-0110)` writes `ADR-0110` without `core`; in a product a bare ID points at the product's own ADRs. | fixed in `d68d9e62` |

Verdict: blocked

## Round 2 – 2026-12-11 – `d68d9e62`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
