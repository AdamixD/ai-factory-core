# Review record: 327-sync-train-pilot-fixes

## Round 1 – 2026-12-08 – `4ea22f9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | standards | docs/runbooks/product-sync.md:145 | GR-GIT-005 | The hand merge of an older product's first sync (also in the sync pull request body, `generator/factory/product.py:641`, and `docs/tech.md:358`, `docs/tech.md:405`) merges a pull request with red checks; neither GR-GIT-005 nor `AGENTS.md` has an exception for it. | fixed in `d040642` |
| R1-2 | P1 | spec | scripts/merge-pr.sh:159 | FR-003, AC US2/1 | The note runs only in products, but names `docs/runbooks/product-sync.md`, which products do not have; it must name ai-factory-core's runbook. | fixed in `f248aa0` |
| R1-3 | P1 | spec | generator/tests/test_product_sync.py:370 | AC US1/3 | No test covers the local run without `--pr` naming the missing rules. | fixed in `f248aa0` |
| R1-4 | P1 | spec | stacks/common/template/docs/runbooks/bootstrap.md:36 | AC US3/4 | No test or recorded check covers steps 2 and 7: the protocol branch and the dispatch loop were never run. | fixed in `f248aa0` |
| R1-5 | P3 | standards | scripts/merge-pr.sh:180 | – | A failed visibility read is treated as a public repository instead of an unread one. | fixed in `f248aa0` |
| R1-6 | P3 | standards | scripts/tests/test_merge_pr_core_sync.sh:508 | – | No case covers an unreadable single policy or a failed visibility read. | fixed in `f248aa0` |
| R1-7 | P3 | spec | docs/runbooks/sync-app.md:44 | II | `docs/runbooks/bootstrap.md` is named as a core file; it is the product's. | fixed in `f248aa0` |

Verdict: blocked

## Round 2 – 2026-12-08 – `d040642`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-08 – `00c48a3`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | spec | docs/roadmap.md:23 | FR-31, ADR-0044 | T-28 and T-32 are set to `done` in their own unmerged pull request; the roadmap format defines `done` as merged. | deferred: #339 |

Verdict: pass with remarks

## Round 4 – 2026-12-08 – `fe3a0c3`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

Scope: narrow

Escalated: Tak, rundy 4–5 dla #340 i #341 (Recommended)

No findings.

Verdict: pass
