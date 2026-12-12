---
status: proposed
date: 2026-12-12
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0073
---
# ADR-0120 Register cells that list IDs merge as the union of the IDs each side added

## Context and Problem Statement
The register driver (`scripts/merge_registers.py`, ADR-0073) merges a row that both sides changed cell
by cell. It stops with a conflict when the same cell was changed differently. On 2026-12-12 the maintainer
asked for fewer manual stops of the merge train (T-108, #693). A recon of that day's base merges (spec 693,
research R1) found the following:

- The train already merges register rows with the driver. A merge the driver resolves already needs no
  review round (ADR-0071).
- The one register conflict the driver could not resolve was a "Refined by" cell of the ADR index to which
  both sides had added an ID, because each branch added an ADR refining the same one. It happened twice:
  #680, merge `9c946632`, ADR-0062: base `ADR-0084, ADR-0097`, one side added ADR-0116, the other ADR-0117;
  and #685, merge `25be45e4`, ADR-0097.
- Each time someone merged by hand and kept both IDs in ascending order. Each time the resolved merge then
  cost a technical review round.

The same shape can occur in every column that holds only a list of IDs: a requirement's "Source", and the
roadmap's "FR" and "After". Should the driver merge such a cell itself, and where must it stop?

## Decision Drivers
- Fewer manual stops of the train (the maintainer, 2026-12-12).
- A merge the driver makes must be one that no reviewer needs to see, because the review-record check counts
  it as git's own merge (ADR-0071).
- A removal of an ID (a dependency dropped, a refinement withdrawn) is a decision and is never undone silently.
- The rule is checkable from the cell's text alone. It must also work in products, whose registers may have
  other columns.

## Considered Options
1. The union, when on all three sides the cell is purely a list of distinct IDs and each side only added IDs.
2. The union of any two lists of IDs, whatever each side removed or reordered.
3. A union for named columns only ("Refined by").
4. No change: keep resolving such cells by hand.

## Decision Outcome
Chosen option: "1", because two independent additions to a set of references have exactly one right merge,
and anything else in the cell stays a decision for a person.

- **Which cells.** The rule applies only where the cell clashes (both sides changed it, differently). On the
  base and on both sides, the cell's trimmed text must be either empty (`–`, `-` or nothing) or IDs of the kinds
  the driver keys rows by (`FR-NN`, `NFR-NN`, `CR-NNN`, `ADR-NNNN`, `vault:ADR-NNNN`, `E<n>`, `US-NN`, `T-NN`),
  joined by exactly `, `, with no ID repeated. Links, arrows, `;`, issue numbers or any other text make the cell
  a conflict, as before.
- **Only added.** Each side's list, with the IDs the base lacks taken out, must equal the base's list in the
  base's order. A removal or a reorder on either side is a conflict, as before.
- **The result.** Every ID appears once. When the base and both sides are each in ascending order (prefix, then
  number, then suffix), the result is in ascending order. Otherwise it is the current side's list (`%A`)
  followed by the IDs that only the other side added, in its order. The cell keeps the current side's spacing.
  The train merges the head into the base tip, so there the current side is `develop`. The review-record check
  re-merges each merge commit in its own parent order and gets the same result.
- Nothing else of ADR-0073 changes: the conflict message, the markers, the row and table rules, and the train.

### Consequences
- Good: the observed "Refined by" case merges in the train with no hand merge and no review round. The
  driver's result is byte-identical to both hand resolutions, `9c946632` and `25be45e4`.
- Good: the rule needs no column names, so a product's own ID-list columns get it too.
- Bad: two different additions that should not both stand (say, two items that each claimed to be the only one
  after another) are no longer caught by the merge. `Document IDs` still checks that every ID exists, and
  the review of the pull request that added each one still applies.
- Bad: in the fallback order, the position of the other side's IDs depends on which side is current, so a hand
  merge in the other direction can put the same IDs in another order.

### Confirmation
`scripts/tests/test_merge_registers.py` covers the union (the observed "Refined by" case, an empty base, an ID
added on both sides, ascending and non-ascending lists, numeric order). It also checks that a removal, a
reorder, a mapping `FR-14 → FR-26`, a "Source" with prose, a list of links and a repeated ID still conflict.
`scripts/tests/test_update_branch.sh` runs the case through the train. Both run in CI.

## Pros and Cons of the Options

### 1. The union of pure additions to pure ID lists
- Good: resolves exactly the observed case and its siblings in other columns.
- Good: a removal, a reorder or prose still stops, so no decision is lost.
- Bad: a check on the cell's text more in the driver.

### 2. Any union of two ID lists
- Good: resolves more clashes.
- Bad: silently undoes a removal made on one side (a withdrawn refinement, a dropped dependency).

### 3. Named columns only
- Good: the smallest change.
- Bad: column names differ between core and products, and a name says nothing about whether the cell holds
  only IDs (the requirement register's "Source" often holds prose).

### 4. No change
- Good: nothing to build.
- Bad: every pair of parallel refining ADRs costs a hand merge and a technical round, which is the stop the
  maintainer asked to remove.

## More Information
- Refines ADR-0073 (the cell merge of the register driver). It relies on ADR-0003 (the train updates locally)
  and ADR-0071 (a merge the driver gives needs no round).
- Spec `specs/693-train-register-lists/`, roadmap T-108 (#693), epic E9 (#534).
- In the same change, the train's dry run predicts the update and its conflict line names register rows apart
  from other files. That needs no ADR of its own: it is a report, not a merge rule.
