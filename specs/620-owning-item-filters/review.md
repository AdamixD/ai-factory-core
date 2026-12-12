# Review record: 620-owning-item-filters

## Round 1 – 2026-12-11 – `43fff05b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | dashboard/e2e/work.spec.ts:34 | FR-24, ADR-0037, T027 | The new states "work filtered by epic", "work filtered by item" and "delivery filtered by epic" call `checkState`, but the range adds no baseline for them. The Work, Delivery, execution card and Plan baselines predate the new columns, badges and Plan line. | fixed in `a96d6995` |
| R1-2 | P1 | spec | dashboard/src/lib/owner-view.tsx:33 | FR-006, AC US1/5 | FR-006 and AC US1/5 say an unknown item or epic shows "–" wherever it is shown. `OwnerBadges` leaves the card's badges out, so the card never shows "–". Render "–" or amend FR-006 and AC US1/5. | fixed in `51398757` |
| R1-3 | P1 | spec | dashboard/src/app/Live.test.tsx:53 | AC US4/2, T023 | No test covers that an active Epic or Item filter excludes a live pull request whose issue the snapshot does not list. | fixed in `51398757` |
| R1-4 | P1 | spec | dashboard/src/features/work/WorkPage.tsx:43 | FR-011 | Work's and Delivery's search text now matches the item and epic labels, but no test searches by one. | fixed in `51398757` |
| R1-5 | P1 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:369 | FR-37, ui-patterns/text-overflow | At 1280 px the two new columns push Delivery's Cost column, FR-37's per-pull-request estimate, out of view behind a horizontal scroll that nothing hints at. In "delivery filtered by epic" it is cut mid-word. | fixed in `51398757` |
| R1-6 | P1 | ui | dashboard/e2e/work.spec.ts:30 | AC US2/4, AC US4/2, AC US1/5 | Three scenarios with a visible outcome have no end-to-end state: a known item without open pull requests (no results, US-06 chosen), a live pull request of an unlisted issue ("–, next snapshot" in Item and Epic), and a pull request whose branch names no issue ("–"). | fixed in `51398757` |
| R1-7 | P2 | standards | scripts/tests/test_factory_dashboard.py:1597 | – | The spec 620 tests come after `if __name__ == "__main__": unittest.main()`, so running the file directly skips them. | fixed in `51398757` |
| R1-8 | P2 | spec | dashboard/src/app/Delivery.test.tsx:431 | AC US2/6 | No test checks that the window's measures stay the same under an Epic filter. | fixed in `51398757` |
| R1-9 | P2 | spec | dashboard/src/domain/owner.test.ts:45 | US3 Independent Test, T022 | No open pull request of the fixture names the Bug #21 under US-04, so neither `openPullRequestsOf` nor Plan's count is tested with a Bug under the item. | fixed in `51398757` |
| R1-10 | P2 | spec | specs/620-owning-item-filters/tasks.md:113 | SC-004, T028 | The spec directory records no measurement of SC-004 (core's document grows by less than 150 KB). | fixed in `51398757` |
| R1-11 | P2 | ui | dashboard/src/features/work/WorkPage.tsx:169 | ui-patterns/text-overflow | At 1280 px Work's Updated column no longer fits: its header and dates are cut at the table's right edge, and nothing shows that the table scrolls. | fixed in `51398757` |
| R1-12 | P2 | ui | dashboard/src/features/plan/PlanPage.tsx:143 | heuristic 4 | Plan's "Open pull requests: n" link has no icon and looks like the plain lines around it, while every other link of the card has one. | fixed in `51398757` |
| R1-13 | P3 | standards | scripts/factory_dashboard.py:685 | – | The item rule chains two conditional expressions on one line; an if/elif/else would read clearer. | carried: R2-2 |
| R1-14 | P3 | standards | dashboard/src/lib/owner-view.tsx:11 | – | `OwnerPart` repeats `OwnerFilter` of dashboard/src/lib/owner.tsx. | carried: R2-3 |
| R1-15 | P3 | ui | dashboard/src/lib/owner-view.tsx:33 | heuristic 6 | The card's two owner badges have no visible "Item" or "Epic" word ("Pull request #14 · #24 · #40"). | carried: R2-4 |
| R1-16 | P3 | ui | dashboard/src/domain/owner.ts:63 | heuristic 6 | The Item and Epic filter options show only the code (`#40`, `#7`), not the title. | carried: R2-5 |

Verdict: blocked

## Round 2 – 2026-12-11 – `a96d6995`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | ui | specs/620-owning-item-filters/spec.md:69 | AC US1/5, FR-006 | The amended scenario adds two visible outcomes for a pull request whose branch names no issue: "–" in Delivery's merged table, and an execution card with no item or epic badge. Only the Work case is tested (`work with a pull request without an issue`); no Delivery test or end-to-end state reaches a merged row or a card without an owner. | fixed in `62171091` |
| R2-2 | P3 | standards | scripts/factory_dashboard.py:685 | – | The item rule chains two conditional expressions on one line; an if/elif/else would read clearer. | carried: R3-1 |
| R2-3 | P3 | standards | dashboard/src/lib/owner-view.tsx:11 | – | `OwnerPart` repeats `OwnerFilter` of dashboard/src/lib/owner.tsx. | carried: R3-2 |
| R2-4 | P3 | ui | dashboard/src/lib/owner-view.tsx:33 | heuristic 6 | The card's two owner badges have no visible "Item" or "Epic" word ("Pull request #14 · #24 · #40"). | carried: R3-3 |
| R2-5 | P3 | ui | dashboard/src/domain/owner.ts:63 | heuristic 6 | The Item and Epic filter options show only the code (`#40`, `#7`), not the title. | carried: R3-4 |

Verdict: blocked

## Round 3 – 2026-12-11 – `62171091`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/factory_dashboard.py:685 | – | The item rule chains two conditional expressions on one line; an if/elif/else would read clearer. | deferred: #658 |
| R3-2 | P3 | standards | dashboard/src/lib/owner-view.tsx:11 | – | `OwnerPart` repeats `OwnerFilter` of dashboard/src/lib/owner.tsx. | deferred: #658 |
| R3-3 | P3 | ui | dashboard/src/lib/owner-view.tsx:33 | heuristic 6 | The card's two owner badges have no visible "Item" or "Epic" word ("Pull request #14 · #24 · #40"). | deferred: #658 |
| R3-4 | P3 | ui | dashboard/src/domain/owner.ts:63 | heuristic 6 | The Item and Epic filter options show only the code (`#40`, `#7`), not the title. | deferred: #658 |
| R3-5 | P3 | ui | dashboard/e2e/delivery.spec.ts:40 | AC US1/5 | The `withoutIssue` fixture nulls `issue` and `item` but keeps `times.issue_opened`, so the new baseline of the card shows "Issue opened" and "Issue → first commit" for a pull request with no issue, which the collector never produces (`issue_opened` is null without an issue). | deferred: #658 |

Verdict: pass with remarks

## Round 4 – 2026-12-11 – `649492e5`

Kind: technical – base merge: develop's T-99 (#642) conflicted with this branch in 36 end-to-end baselines; all 50 changed baselines were retaken in the pinned container.

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 5 – 2026-12-11 – `5cff0247`

Kind: technical – ci: Dashboard app failed on the light baseline of the execution card with a step under a minute, rendered under emulation 6 px further down; CI's image replaces it.

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 6 – 2026-12-12 – `adc83e30`

Escalated: Tak, pozwalam (rekomendowane)

Kind: technical – base merge: develop's T-90 (#577) and this branch both added tests after "delivery since the latest release" in dashboard/e2e/delivery.spec.ts; both sets are kept.

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
