---
name: af-roadmap
description: "Write or refresh the product's development plan docs/roadmap.md (stage, gate, rolling-wave items) and open issues for ready items. Use after product grilling, at a stage gate, after a change request, or when asked what to build next or to plan the product."
metadata:
  author: ai-factory-core
  scope: "kind:product"
---

# af-roadmap

`docs/roadmap.md` is the product's plan and the record of its **stage** (FR-14,
ADR-0025). The router reads the stage from it; agents read the order of work from
it; GitHub issues exist only for the nearest `ready` items. This skill is its only
writer. The format is in
[references/roadmap-format.md](references/roadmap-format.md); CI `Roadmap`
(`scripts/ci/check_roadmap.py`) checks it.

Plan as a **rolling wave**: the current epic in detail (Now), the next stages as
epics with entry conditions and open questions (Next), the rest as epics per area
(Later). Detail arrives just in time: a user story's specification comes from
feature grilling when it starts, not from the roadmap.

## Steps

1. **Ground.** Read `.factory/factory.yaml` (`ui` decides the stage list), the
   register `docs/requirements/requirements.md` (every FR row and its status),
   `docs/sources/README.md`, `docs/GLOSSARY.md` and `docs/domain-model.md` if they
   exist, the existing `docs/roadmap.md`, and the open issues (`gh issue list`).
   Done when you can name the current stage and every FR that is not
   `deprecated`.
2. **Check the gate.** The plan is first written at the P0 → P1 gate: product
   grilling is done and the register holds accepted Must requirements. With no
   accepted FR rows, stop and name the step that is missing (`af-grilling` at
   product level, then `af-requirements`). When moving the stage, confirm the
   gate's "Done when" holds (for P2 → P3 an acceptance record from `af-prototype`;
   for P3 → P4 a valid `contracts/openapi.yaml` from `af-derive-model`). Done when
   the stage you will write is justified by evidence in the repository.
3. **Write or refresh** `docs/roadmap.md` in the format:
   - **Now**: user stories of the current epic, one sentence each, with FR,
     `after:` and state. For a prototype (P1): a **walking skeleton** first (layout,
     navigation, one flow end to end on mocks), then Must stories by data
     dependency (a catalogue before what uses it), then Should.
   - **Next**: epics of the following stages, with the entry condition and open
     questions (`needs-clarification`, `decide-at: <stage>`).
   - **Later**: epics per area with their FR, no user stories; Could and uncertain
     requirements as `deferred` with a return condition.
   - Every FR that is not `deprecated` appears in at least one item.
   - On a change request: an item that no longer applies becomes `dropped` with
     the reason and the CR; IDs are never reused; new FR get items.
   Done when `python3 scripts/ci/check_roadmap.py` prints `[ok] Roadmap`.
4. **Propose issues** for the nearest `ready` items without one, at most three:
   for each, the title `<ID> <item>` and a body with the FR, `after:` and a link to
   `docs/roadmap.md`. Ask the maintainer; on a yes, create each with
   `gh issue create --title … --body …` and write `#<number>` into the row. With
   no yes, or `gh` unavailable, print the titles and bodies and leave Issue as `–`.
   Done when every proposed item has an issue or the maintainer declined.
5. **Report** in the conversation, in the maintainer's language: the stage and
   its gate, the Now items in order, the open questions with their `decide-at`,
   and the next step (usually `af-grilling` at feature level for the first `ready`
   item). The roadmap change goes in a `docs/` pull request (lean path), together
   with the requirement change that caused it.
