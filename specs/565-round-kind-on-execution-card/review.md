# Review record: 565-round-kind-on-execution-card

## Round 1 – 2026-12-11 – `7668ebb8`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | dashboard/src/features/delivery/ExecutionPage.tsx:207 | AC US1/3 | No card test renders a round with `kind: "technical"` (a `Kind:` line the gate rejects): the "Technical" / "Techniczna" label and its exclusion from the review count are untested; only the contract side is (also reported by axis spec as P2). | fixed in `3ab0cb1b` |
| R1-2 | P1 | ui | dashboard/e2e/delivery.spec.ts:94 | AC US2/2 | No end-to-end state reaches a long escalation or a long reason, so no screenshot shows the Escalation and Kind cells wrapping inside the 11-column table without widening it past the card. | fixed in `3ab0cb1b` |
| R1-3 | P3 | standards | scripts/factory_dashboard.py:269 | – | `line[match.end() - 1:]` depends on `review_rules.KIND` ending on `\S`; a change of that pattern would silently cut or add a character of the reason. | fixed in `3ab0cb1b` |
| R1-4 | P3 | standards | dashboard/e2e/delivery.spec.ts:132 | – | The record of #553's shape is written twice by hand (here and `technicalRounds` in `Delivery.test.tsx`), and the copies already differ. | fixed in `3ab0cb1b` |
| R1-5 | P3 | spec | dashboard/src/features/delivery/ExecutionPage.tsx:353 | plan Design 4 | The reason is rendered through `<Inline>`, which shows code spans as code without their backticks; the clarification says "verbatim" and neither the plan nor T009 names this rendering. | fixed in `3ab0cb1b` |
| R1-6 | P3 | spec | specs/565-round-kind-on-execution-card/tasks.md:105 | tasks T018 | The committed baselines were rendered in the pinned container under emulation, while the clarification and T018 call for CI's baselines through `e2e:accept`. | fixed in `3ab0cb1b` |
| R1-7 | P3 | spec | docs/tech.md:1697 | FR-010 | The execution card paragraph omits the plain "Technical" label that FR-003 names for a `Kind:` line the gate rejects. | fixed in `3ab0cb1b` |
| R1-8 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:200 | ui-patterns | On records without a technical round the Kind column repeats the Round column on every row ("1 – Review round 1"). | carried: R2-1 |

Verdict: blocked

## Round 2 – 2026-12-11 – `3ab0cb1b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:200 | ui-patterns | On records without a technical round the Kind column repeats the Round column on every row ("1 – Review round 1"); the layout is the grilling's answer Q2. | carried: R3-2 |
| R2-2 | P3 | ui | dashboard/e2e/__screenshots__/delivery.spec.ts/execution-card-with-a-technical-and-an-escalated-round-light.png | web-interface-guidelines | The wrapped reason in the Kind cell breaks the identifier "US-17" at its hyphen ("US-" / "17"), light and dark. | carried: R3-3 |
| R2-3 | P3 | standards | dashboard/src/test/rounds.ts:11 | – | `REASON_553` and `rounds553` are exported but no other module imports them; the unit test types the rendered reason by hand. | carried: R3-4 |

Verdict: pass with remarks

## Round 3 – 2026-12-11 – `b9c35179`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P2 | spec | docs/requirements/changes.md:40 | III | CR-026's Impact and the spec's Sources row cite CR-025 as accepted (#589) and CR-026's wording builds on FR-37 as #589 leaves it, while on this branch and on `develop` CR-025 is still `proposed` and FR-37 lacks its wording; merged before #589, the register would contradict itself. | deferred: #595 |
| R3-2 | P3 | ui | dashboard/src/features/delivery/ExecutionPage.tsx:200 | ui-patterns | On records without a technical round the Kind column repeats the Round column on every row ("1 – Review round 1"); the layout is the grilling's answer Q2. | deferred: #595 |
| R3-3 | P3 | ui | dashboard/e2e/__screenshots__/delivery.spec.ts/execution-card-with-a-technical-and-an-escalated-round-light.png | web-interface-guidelines | The wrapped reason in the Kind cell breaks the identifier "US-17" at its hyphen ("US-" / "17"), light and dark. | deferred: #595 |
| R3-4 | P3 | standards | dashboard/src/test/rounds.ts:11 | – | `REASON_553` and `rounds553` are exported but no other module imports them; the unit test types the rendered reason by hand. | deferred: #595 |

Verdict: pass with remarks

## Round 4 – 2026-12-11 – `c37000c8`

Kind: technical – base merge: merging develop (#575, #576, #592, #594) conflicted in `scripts/factory_dashboard.py`, where develop's `link_registers` and this branch's `round_line` and `round_kind` were added at the same place; both were kept unchanged.

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
