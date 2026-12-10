# Review record: 237-delivery-metrics

## Round 1 – 2026-12-10 – `94c291e6`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/features/work/WorkPage.tsx:138 | E4, UX-NAV-01 | The new "Card" column makes Work in progress wider than the 1280 px viewport, which clips the table's controls and the top bar; the link repeats in every row. | fixed in `4af0d0d8` |
| R1-2 | P0 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:190 | UX-TEXT-01 | The review rounds table shows each round's date as a raw ISO string instead of a date formatted for the locale. | fixed in `4af0d0d8` |
| R1-3 | P0 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:326 | UX-TABLE-03, E3 | Counts in tables (tokens, requests, failed CI runs, P0–P3 packed into one string) are start-aligned text without tabular figures. | fixed in `4af0d0d8` |
| R1-4 | P1 | spec | dashboard/e2e/delivery.spec.ts:1 | FR-24, ADR-0037, SC-003, T018 | No baseline is committed for the new states, and the existing baselines are not refreshed for the new nav item and the regenerated fixture. | fixed in `fcc88363` |
| R1-5 | P1 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:157 | AC US1/6 | The card of an open pull request does not show its CI state, and no test opens an open pull request's card. | fixed in `4af0d0d8` |
| R1-6 | P1 | spec | dashboard/src/features/graph/GraphPage.tsx:365 | FR-006, SC-002 | The execution card link in the graph's details has no test. | fixed in `4af0d0d8` |
| R1-7 | P1 | ui | dashboard/e2e/delivery.spec.ts:7 | AC US2/4 | No end-to-end state shows a window with no sample or the release window without a tag. | carried: R2-1 |
| R1-8 | P2 | spec | specs/237-delivery-metrics/tasks.md:13 | I | No task of tasks.md is marked done. | fixed in `4af0d0d8` |
| R1-9 | P2 | ui | dashboard/src/app/routes.tsx:101 | UX-NAV-01, UX-NAV-02 | The execution card has no nav item and a found card offers no way back to Delivery. | fixed in `4af0d0d8` |
| R1-10 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:279 | – | The link class string is copied from the unexported one in `src/lib/view.tsx`. | fixed in `4af0d0d8` |
| R1-11 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:262 | – | Durations are computed in the browser although the rule header of `src/domain/delivery.ts` says the numbers come computed; `window` shadows the browser global. | fixed in `4af0d0d8` |
| R1-12 | P3 | standards | scripts/factory_dashboard.py:1076 | – | `read_squashes()` reads the whole history on every build of the local mode, uncached. | fixed in `4af0d0d8` |
| R1-13 | P3 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:220 | – | "P0 0 · P1 1" reads like run-together codes. | fixed in `4af0d0d8` |
| R1-14 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:715 | – | The same reason repeats: under steps and usage of a card without data, and in the alert and every unavailable tile. | carried: R2-5 |
| R1-15 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:705 | – | The steps and rounds tables sort, which breaks the process order. | fixed in `4af0d0d8` |

Verdict: blocked

## Round 2 – 2026-12-10 – `fcc88363`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | ui | dashboard/e2e/delivery.spec.ts:12 | AC US2/4 | The state without a release tag keeps the window's medians and review metrics, which the build never produces; the real screen repeats "no release tag" in three tiles under the alert. | fixed in `18904e59` |
| R2-2 | P1 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:279 | AC US1/3, FR-007 | The steps part says "No step timeline without an execution record." also for an invalid record or `Usage: unknown (…)`, which is false; no test opens a card with an invalid record. | fixed in `18904e59` |
| R2-3 | P2 | spec | docs/tech.md:1462 | II | The card paragraph omits the CI state row of an open pull request, and the Delivery paragraph says every tile shows its reason, which a tile now leaves to the alert. | fixed in `18904e59` |
| R2-4 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:159 | – | The "hide a reason the alert gives" rule is a nested ternary in one tile and another expression in the next; one helper would keep it in one place. | fixed in `18904e59` |
| R2-5 | P3 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:229 | – | Without GitHub the "Open deferred findings" tile repeats the reason under the alert. | fixed in `18904e59` |
| R2-6 | P3 | spec | specs/237-delivery-metrics/tasks.md:35 | – | T009 names the route `execution` and T018 says only the nav item changed the existing baselines. | fixed in `18904e59` |
| R2-7 | P3 | ui | dashboard/src/features/work/WorkPage.tsx:118 | – | The card link wraps to a second line in a row with the Draft badge. | fixed in `18904e59` |
| R2-8 | P3 | ui | dashboard/src/lib/text/pl.ts:817 | – | "CI state of the head" / "Stan CI głowy" is jargon. | fixed in `18904e59` |

Verdict: blocked

## Round 3 – 2026-12-10 – `8488dbb7`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:79 | – | `Delivery` checks `period.start` in two ternaries, and the comment on the no-start rule sits away from the `Measures` line it explains. | deferred: #520 |
| R3-2 | P3 | standards | dashboard/src/app/Delivery.test.tsx:65 | – | The no-tag window is built by hand in the unit test and again in `e2e/delivery.spec.ts`; a shared helper or a fixture from the contract script would keep them in step. | deferred: #520 |

Verdict: pass with remarks

## Round 4 – 2026-12-10 – `e419324f`

Kind: technical – ci: the dark baseline of `work.spec.ts` failing-pull-requests, rendered under amd64 emulation, had the page 2 px to the right; it is taken from CI run 48575762770

Scope: narrow

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
