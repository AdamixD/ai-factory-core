# Roadmap format (`docs/roadmap.md`)

```markdown
# Roadmap – formula-maker

## Stage
- Current: P1
- Stages: P0a, P0b, P1, P2, P3, P4, P5
- Gate: P2 – the product owner accepts prototype v1 (af-prototype)
- Done when: every Now item is done

## Now
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| US-01 | Walking skeleton: layout, navigation, raw material list on mocks | FR-01 | – | done | #12 | – |
| US-02 | Edit phases and percentages of a formula | FR-02, FR-03 | US-01 | ready | #14 | – |

## Next
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E2 | P2 acceptance of prototype v1 | FR-01, FR-02, FR-03 | US-02 | planned | – | – |
| E3 | P3 data model and contract 0.x | FR-02 | E2 | needs-clarification | – | linear versions or variants? decide-at: P3 |

## Later
| ID | Item | FR | After | State | Issue | Notes |
|---|---|---|---|---|---|---|
| E5 | Backend: formulas | FR-02, FR-03 | E3 | planned | – | – |
| E6 | Costs | FR-07 | – | deferred | – | after the first release, if the PO asks again |
```

## Stage

| Item | Rule |
|---|---|
| Current | one stage of the list |
| Stages | `ui: web`: `P0a, P0b, P1, P2, P3, P4, P5`; `ui: none`: `P0a, P0b, P3, P4, P5` |
| Gate | the next stage and what passes it, naming the skill that produces the evidence |
| Done when | a checkable condition |

| Stage | Meaning | Evidence that passes it |
|---|---|---|
| P0a | intake of source materials | sources archived (`af-intake`) |
| P0b | product grilling | accepted FR rows, glossary, domain model |
| P1 | prototype on mocks (`web/`) | every Now user story `done` |
| P2 | acceptance of the prototype | `docs/ux/acceptance/prototype-vN.md` (`af-prototype`) |
| P3 | data model and contract | `docs/data-model.md`, valid `contracts/openapi.yaml` 0.x (`af-derive-model`) |
| P4 | backend against the contract | per the backend stack |
| P5 | delivery | per the product |

With `ui: none`, P3 derives the contract from the sources (API collections,
sample payloads) and the domain model; there is no prototype.

## Items

One table per horizon with exactly the header above. Columns:

| Column | Rule |
|---|---|
| ID | `E<n>` (epic) or `US-<nn>` (user story); unique; never reused, also after `dropped` |
| Item | one sentence, in English |
| FR | FR IDs, comma-separated, or `–`; never a `deprecated` row (a `dropped` item after a change request cites the replacing FR or `–`; its Notes carry the trace) |
| After | IDs that must be `done` first, comma-separated, or `–`; no cycles |
| State | see below |
| Issue | `#<number>` or `–` |
| Notes | `–` or the text the state requires |

| State | Meaning | Notes |
|---|---|---|
| `planned` | known, dependencies or questions remain | – |
| `ready` | every `after:` item is `done`, no open question | – |
| `in-progress` | a branch or pull request exists | – |
| `done` | merged | – |
| `needs-clarification` | open questions block it | the questions and `decide-at: <stage>` |
| `deferred` | consciously outside the current scope | the return condition |
| `dropped` | no longer applies | the reason and, after a change request, its ID from `docs/requirements/changes.md` (for example `CR-003`; CI `Document IDs` checks it exists) |

Horizons: **Now** holds the current epic's user stories (issues only for the
nearest one to three `ready` ones); **Next** the next stages as epics; **Later**
epics per area without user stories. Every FR that is not `deprecated` appears in
at least one item.
