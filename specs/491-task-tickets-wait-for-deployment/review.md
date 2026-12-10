# Review record: 491-task-tickets-wait-for-deployment

## Round 1 – 2026-12-10 – `3174f927`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P2 | standards | scripts/tests/test_tracker_sync_projection.py:426 | ADR-0094 | `test_t_row_done_with_merged_work_before_the_first_release_is_done` cannot fail (old rule, new rule and a `shipped()` that ignores the pull request all give Done), and its comment claims docs-only coverage it does not give; no test shows a merged `docs/` pull request after a release holding a `T-` row in Ready for Deployment. | fixed in `72f6413d` |
| R1-2 | P2 | spec | specs/491-task-tickets-wait-for-deployment/ | SC-001 | SC-001 (T-56, T-57, T-59 and T-65 compute Ready for Deployment in a projection of core) has no recorded result and no task in tasks.md. | fixed in `cbf34691` |
| R1-3 | P3 | spec | scripts/tests/test_tracker_sync_projection.py:412 | AC US1/1, AC US3/2 | The Ready for Deployment step does not assert "no fixVersion" (US1/1), and no Epic test asserts the reason "roadmap row done" (US3/2). | fixed in `72f6413d` |
| R1-4 | P3 | spec | docs/tech.md:869 | II | "or when its row is `done` and none of its items is Ready for Deployment (then the Epic is Ready for Deployment)" can be read as the opposite of ADR-0094 and FR-004. | fixed in `72f6413d` |

Verdict: pass with remarks

## Round 2 – 2026-12-10 – `cbf34691`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
