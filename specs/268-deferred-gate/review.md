# Review record: 268-deferred-gate

## Round 1 – 2026-12-07 – `9d44dde`

Axes: spec, standards

Reviewers: sequential, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/ci/sync_exemption.py:124 | FR-001 | `lock_tag` raises `Unreadable` for a parseable merge-base lock with `core.tag: null` (a product made from an unreleased core, docs/tech.md:332, 379), so the first sync pull request of such a product is no longer exempt; FR-001 and the edge case refuse only a lock that cannot be parsed, yet scripts/tests/test_sync_exemption.py:332 asserts the refusal. | fixed in `f48f7b9` |
| R1-2 | P3 | spec | docs/tech.md:293 | FR-006 | The `managed:` path refusals omit the `.` segment that `relative_inside` refuses and stacks/README.md names. | fixed in `997dc6a` |

Verdict: blocked

## Round 2 – 2026-12-07 – `b3d4394`

Axes: spec, standards

Reviewers: sequential, claude-opus-5-5

No findings.

Verdict: pass
