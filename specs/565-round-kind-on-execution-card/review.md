# Review record: 565-round-kind-on-execution-card

## Round 1 – 2026-12-11 – `e03f0c4b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | dashboard/src/features/delivery/ExecutionPage.tsx:207 | AC US1/3 | No card test renders a round with `kind: "technical"` (a `Kind:` line the gate rejects): the "Technical" / "Techniczna" label and its exclusion from the review count are untested; only the contract side is (also reported by axis spec as P2). | open |
| R1-2 | P1 | ui | dashboard/e2e/delivery.spec.ts:94 | AC US2/2 | No end-to-end state reaches a long escalation or a long reason, so no screenshot shows the Escalation and Kind cells wrapping inside the 11-column table without widening it past the card. | open |
| R1-3 | P3 | standards | scripts/factory_dashboard.py:269 | – | `line[match.end() - 1:]` depends on `review_rules.KIND` ending on `\S`; a change of that pattern would silently cut or add a character of the reason. | open |
| R1-4 | P3 | standards | dashboard/e2e/delivery.spec.ts:132 | – | The record of #553's shape is written twice by hand (here and `technicalRounds` in `Delivery.test.tsx`), and the copies already differ. | open |
| R1-5 | P3 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:353 | plan Design 4 | The reason is rendered through `<Inline>`, which shows code spans as code without their backticks; the clarification says "verbatim" and neither the plan nor T009 names this rendering. | open |
| R1-6 | P3 | spec | specs/565-round-kind-on-execution-card/tasks.md:105 | tasks T018 | The committed baselines were rendered in the pinned container under emulation, while the clarification and T018 call for CI's baselines through `e2e:accept`. | open |
| R1-7 | P3 | spec | docs/tech.md:1697 | FR-010 | The execution card paragraph omits the plain "Technical" label that FR-003 names for a `Kind:` line the gate rejects. | open |
| R1-8 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:200 | ui-patterns | On records without a technical round the Kind column repeats the Round column on every row ("1 – Review round 1"). | open |

Verdict: blocked
