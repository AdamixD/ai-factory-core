# Review record: 237-delivery-metrics

## Round 1 – 2026-12-10 – `94c291e6`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | ui | dashboard/src/features/work/WorkPage.tsx:138 | E4, UX-NAV-01 | The new "Card" column makes Work in progress wider than the 1280 px viewport, which clips the table's controls and the top bar; the link repeats in every row. | open |
| R1-2 | P0 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:190 | UX-TEXT-01 | The review rounds table shows each round's date as a raw ISO string instead of a date formatted for the locale. | open |
| R1-3 | P0 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:326 | UX-TABLE-03, E3 | Counts in tables (tokens, requests, failed CI runs, P0–P3 packed into one string) are start-aligned text without tabular figures. | open |
| R1-4 | P1 | spec | dashboard/e2e/delivery.spec.ts:1 | FR-24, ADR-0037, SC-003, T018 | No baseline is committed for the new states, and the existing baselines are not refreshed for the new nav item and the regenerated fixture. | open |
| R1-5 | P1 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:157 | AC US1/6 | The card of an open pull request does not show its CI state, and no test opens an open pull request's card. | open |
| R1-6 | P1 | spec | dashboard/src/features/graph/GraphPage.tsx:365 | FR-006, SC-002 | The execution card link in the graph's details has no test. | open |
| R1-7 | P1 | ui | dashboard/e2e/delivery.spec.ts:7 | AC US2/4 | No end-to-end state shows a window with no sample or the release window without a tag. | open |
| R1-8 | P2 | spec | specs/237-delivery-metrics/tasks.md:13 | I | No task of tasks.md is marked done. | open |
| R1-9 | P2 | ui | dashboard/src/app/routes.tsx:101 | UX-NAV-01, UX-NAV-02 | The execution card has no nav item and a found card offers no way back to Delivery. | open |
| R1-10 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:279 | – | The link class string is copied from the unexported one in `src/lib/view.tsx`. | open |
| R1-11 | P3 | standards | dashboard/src/features/delivery/DeliveryPage.tsx:262 | – | Durations are computed in the browser although the rule header of `src/domain/delivery.ts` says the numbers come computed; `window` shadows the browser global. | open |
| R1-12 | P3 | standards | scripts/factory_dashboard.py:1076 | – | `read_squashes()` reads the whole history on every build of the local mode, uncached. | open |
| R1-13 | P3 | ui | dashboard/src/features/delivery/DeliveryPage.tsx:220 | – | "P0 0 · P1 1" reads like run-together codes. | open |
| R1-14 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:715 | – | The same reason repeats: under steps and usage of a card without data, and in the alert and every unavailable tile. | open |
| R1-15 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:705 | – | The steps and rounds tables sort, which breaks the process order. | open |

Verdict: blocked
