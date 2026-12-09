# Review record: 436-live-dashboard

## Round 1 – 2026-12-09 – `ae5559f`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/lib/text/en.ts:62 | UX-TEXT-02 | The banner for any other failed status says "GitHub answered HTTP 502; …": it shows a status code and gives no next step (the Polish text likewise, pl.ts:65; `failureText` in view.tsx builds the code). | fixed in `c6abe72` |
| R1-2 | P1 | ui | dashboard/e2e/live.spec.ts:50 | AC US2/3 | "refresh reads again" stubs the same pull requests for both reads with a fixed clock, so its final state equals the first live read (the `work-in-progress-refreshed-*` baselines match `work-in-progress-live-*`); the new data after "Refresh" is never asserted end to end. | fixed in `c6abe72` |
| R1-3 | P2 | standards | dashboard/src/domain/dashboard.ts:233 | – | `FAILED`, `PASSED`, `checksOf` and `BRANCH` copy `scripts/factory_status.py` and `scripts/ci/process_rules.py` by hand with no test that compares them, so a change on the Python side silently makes the live state and item differ from the snapshot's. | fixed in `c6abe72` |
| R1-4 | P2 | standards | dashboard/src/api/provider.tsx:135 | – | Every error that is not a `LiveError` becomes `network`, including a malformed JSON body (`response.json()` in live.ts:236 is not wrapped) and programming errors; the user reads "could not be reached" and the cause is not logged. | fixed in `c6abe72` |
| R1-5 | P2 | spec | dashboard/src/api/live.ts:156 | FR-007 | `needed` counts the heads of the previous read (or the snapshot's count), not pull requests opened since, nor pages beyond 100 check runs or statuses, so a refresh can pass the check and still run out mid-way; the estimate and its limits are not stated in the spec, plan or ADR-0084. | fixed in `c6abe72` |
| R1-6 | P2 | ui | dashboard/src/lib/view.tsx:165 | ui-patterns heuristic 4 | `useClock` forces `hourCycle: "h23"` and does not use the catalogue's formatting, so one screen shows the same moment as "9:50 AM" in the header and "09:50" in the panels; without a date, a snapshot of an earlier day next to a live read looks minutes apart. | fixed in `c6abe72` |
| R1-7 | P2 | ui | dashboard/src/lib/text/en.ts:55 | ui-patterns heuristic 9 | Every live-failure banner ends with "the pull requests stay as their source label shows", sending the reader to another label instead of saying what the list shows (Polish likewise). | fixed in `c6abe72` |
| R1-8 | P3 | standards | dashboard/src/domain/dashboard.ts:274 | – | `isFinal` lowercases `run.status` and `status.state` without the guard `results()` applies, so a check run without `status` throws. | fixed in `c6abe72` |
| R1-9 | P3 | standards | dashboard/src/api/live.test.ts:139 | – | `expect(source.applies(snapshot())).toBe(true)` repeats line 135; the one-line `Object.assign(...) && (...)` fixtures at 137–138 are hard to read. | fixed in `c6abe72` |
| R1-10 | P3 | standards | dashboard/e2e/csp.spec.ts:21 | – | The local `const console` shadows the global `console`. | fixed in `c6abe72` |
| R1-11 | P3 | spec | dashboard/src/api/live.ts:87 | spec Edge Cases | `MAX_PAGES = 10` stops after 1000 check runs or statuses and computes the state from a partial list; the spec says every page is read, and the cap is recorded nowhere. | fixed in `c6abe72` |
| R1-12 | P3 | spec | dashboard/src/app/Live.test.tsx:137 | SC-003 | The label test leaves out `/graph` and checks only that one label exists per page; `e2e/csp.spec.ts` visits all nine pages without asserting labels. | fixed in `c6abe72` |
| R1-13 | P3 | spec | dashboard/src/app/Live.test.tsx:61 | AC US1/2 | The comment says collisions with #30 are hidden, but neither this test nor `live.spec.ts` asserts the collisions list. | fixed in `c6abe72` |
| R1-14 | P3 | spec | specs/436-live-dashboard/tasks.md:60 | – | T019 and T023 are unchecked though the baselines are in the range. | fixed in `c6abe72` |
| R1-15 | P3 | ui | dashboard/src/features/work/WorkPage.tsx:119 | ui-patterns heuristic 4 | "–, next snapshot" is drawn as a status badge in the Review column but as plain text in the Spec Kit column; a placeholder is not a status. | fixed in `c6abe72` |
| R1-16 | P3 | ui | dashboard/src/features/graph/GraphPage.tsx:44 | ui-patterns heading rhythm | On single-panel pages (Graph, Plan, the registers, the top of My branch) the source label floats between the header and the content with equal space around it, not tied to the content. | fixed in `c6abe72` |
| R1-17 | P3 | ui | dashboard/src/lib/text/en.ts:43 | ui-patterns heuristic 2 | The sidebar still says "Local, live" while "live" now means a browser read of the GitHub API. | fixed in `c6abe72` |
| R1-18 | P3 | ui | dashboard/src/lib/view.tsx:187 | web-interface-guidelines | A successful Refresh changes the label and the table but nothing announces it (failures are announced by the alert). | fixed in `c6abe72` |

Verdict: blocked

## Round 2 – 2026-12-09 – `c6abe72`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P2 | spec | dashboard/src/lib/text/en.ts:64 | FR-008 | The banner of kind `http` no longer names the cause: "GitHub did not answer the live read" also shows when GitHub did answer (a 403 that is not the limit, another 4xx or 5xx, a body that is not JSON), and provider.tsx maps a fault of the page itself to `http` too (pl.ts likewise). | fixed in `9aa790d` |
| R2-2 | P3 | standards | dashboard/src/api/provider.tsx:135 | – | The comment calls a failure that is not a `LiveError` "a fault of this page", but the code maps it to `http`, whose banner blames GitHub. | fixed in `9aa790d` |
| R2-3 | P3 | standards | docs/tech.md:881 | – | The clause on the labels' time format splits the Content-Security-Policy explanation; line 872 breaks the file's wrapping. | fixed in `9aa790d` |
| R2-4 | P3 | spec | dashboard/parity.rules.test.ts | – | The parity test serves FR-003, but neither plan.md nor tasks.md names it. | fixed in `9aa790d` |
| R2-5 | P3 | ui | dashboard/src/lib/view.tsx:163 | – | `useClock` says it writes a moment "as the header writes it", but the header shows seconds locally and always the date on a snapshot. | fixed in `9aa790d` |
| R2-6 | P3 | ui | dashboard/src/lib/view.tsx:197 | – | `aria-live` on the label announces a Refresh only when its text changes; a Refresh in the same minute is silent. | fixed in `9aa790d` |
| R2-7 | P3 | ui | dashboard/src/lib/text/en.ts:61 | – | In `notFound`, "the next snapshot reads it again" leaves "it" unclear (the Polish "je" means the repository). | fixed in `9aa790d` |

Verdict: pass with remarks

## Round 3 – 2026-12-09 – `9aa790d`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | dashboard/src/lib/view.tsx:208 | – | The live region's text is a three-level nested ternary on one line and reads `provenance.live?.failure` although the narrowed `live` is in scope; a helper or a constant would read more clearly. | deferred: #437 |

Verdict: pass with remarks

## Round 4 – 2026-12-09 – `877e271`

Escalated: W tym PR, zgoda na rundy 4–5 (Rekomendowane)

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
