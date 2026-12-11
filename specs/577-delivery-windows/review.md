# Review record: 577-delivery-windows

## Round 1 – 2026-12-11 – `534082ef`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | dashboard/src/app/Delivery.test.tsx:136 | AC US3/3 | No test checks that choosing a window, with the select or the toggle buttons, returns the table of merged pull requests to its first page. | fixed in `42dc6cc2` |
| R1-2 | P1 | ui | dashboard/e2e/delivery.spec.ts:28 | AC US2/1, AC US2/3, AC US1/2 | No end-to-end state reaches the 1-day window (2 merges shown as "2" without a rate, or its "No sample" state) or a release window of at most 7 days; only "delivery in 7 days" is new on the desktop. | fixed in `42dc6cc2` |
| R1-3 | P3 | standards | dashboard/src/app/Delivery.test.tsx:71 | – | The `showInUrl` tests reset `window.location.hash` as their last statement, so a failing assertion leaves it set for later tests; the explicit `cleanup()` calls repeat the shared `afterEach`. | fixed in `42dc6cc2` |
| R1-4 | P3 | standards | dashboard/src/app/Delivery.test.tsx:16 | – | `showInUrl` and `url` copy `dashboard/src/app/Graph.test.tsx:30-36` word for word; a shared helper in `dashboard/src/test/` would keep one copy. | carried: R2-1 |
| R1-5 | P3 | standards | dashboard/src/domain/delivery.ts:15 | – | `RATE_MIN_SECONDS` is exported but unused outside its module (the test repeats `7 * 86400`), and its comment "shorter than this, or as long" reads awkwardly. | fixed in `42dc6cc2` |
| R1-6 | P3 | spec | specs/577-delivery-windows/tasks.md:101 | tasks T021 | T021 is unchecked although the range holds the new and changed Delivery baselines. | fixed in `42dc6cc2` |
| R1-7 | P3 | spec | scripts/factory_dashboard.py:28 | plan (Source Code) | The module docstring still says the delivery part holds "the aggregates of three windows". | fixed in `42dc6cc2` |

Verdict: blocked

## Round 2 – 2026-12-11 – `103b025a`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | dashboard/src/app/Delivery.test.tsx:16 | – | `showInUrl` and `url` copy `dashboard/src/app/Graph.test.tsx:30-36` word for word; a shared helper in `dashboard/src/test/` would keep one copy. | deferred: #671 |
| R2-2 | P3 | standards | scripts/factory_dashboard.py:28 | – | The changed docstring line is 155 characters long while the docstring wraps at about 97. | deferred: #671 |
| R2-3 | P3 | standards | dashboard/e2e/delivery.spec.ts:49 | – | The "delivery since a release 3 days ago" test writes the whole release window by hand; nothing checks it against what the contract script writes, so the copy can drift. | deferred: #671 |

Verdict: pass with remarks
