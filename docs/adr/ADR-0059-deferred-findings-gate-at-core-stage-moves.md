---
status: accepted
date: 2026-12-05
decision-date: 2026-12-05
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0059 Deferred-findings gate at core's stage moves

## Context and Problem Statement
ADR-0054 makes open deferred-findings issues (titled `Deferred review findings of #…`) a gate
`deferred-findings` that blocks a product's stage move, and ends its Gate rule with "Core has
no stages and no gate". In core the router only names them beside the next work.

The premise no longer holds:
- ADR-0044 gives core a roadmap with its own stages (`KM2, KM3, KM3b, KM4, KM5`), implemented
  in #191 (issue #184) and required by FR-31. Core's first stage move, KM2 → KM3, is the
  release `v0.1.0` (T-01, #192).
- ADR-0044 wants core to run the products' process; the router's roadmap gates
  `not-in-roadmap` and `issue-parent-mismatch` already apply to core (FR-31).
- The gate exists: `scripts/factory_status.py` computes it and `af-roadmap` step 2 holds it,
  each behind a `kind: product` condition. `af-roadmap`'s core section says "Deferred review
  findings do not block a core stage move (core ADR-0054)".
- Core has one open deferred-findings issue today, #162 (review of #161, ADR-0055).

The maintainer decided in the grilling of #184 to keep the gate out of #184 and decide it
before `v0.1.0` (issue #190).

Does the gate `deferred-findings` hold at core's stage moves?

## Decision Drivers
- Core runs the same mechanisms as the products, so it tests them before the pilots rely
  on them (ADR-0044).
- No finding is lost silently (ADR-0041, ADR-0054); in core, #92 and #111 were closed only
  because the maintainer picked them from a list.
- Cheap: the mechanism exists; only the exception goes.

## Considered Options
1. The gate holds at every core stage move, as in a product.
2. Core keeps no gate; the router only names the findings.
3. The gate holds only at core's stage moves closed by a release tag (not KM4 → KM5).

## Decision Outcome
Chosen option: "1", because ADR-0044 removed the premise of the exception, and a gate that
core runs itself is tested before the pilots depend on it, at the cost of one triage per
stage move.

- **Amends ADR-0054.** Its sentence "Core has no stages and no gate" is replaced by: the gate
  `deferred-findings` applies in core as in a product. Every core stage move (KM2 → KM3,
  KM3 → KM3b, KM3b → KM4, KM4 → KM5) waits until each finding of every open
  deferred-findings issue is resolved in one of the three ways of ADR-0054 (fixed, closed
  with a reason, moved to a named roadmap item or issue of the next stage), and issues change
  only on the maintainer's yes. The rest of ADR-0054 stands unchanged.
- **Router.** `factory_status.py` reports the gate `deferred-findings` (blocks `stage`) in
  core with `github.open_deferred` above zero, and the `next` entry for the findings says
  they are due at the next stage move in core too.
- **Skills.** `af-roadmap` holds the gate at core's stage moves (its core section stops
  exempting them); `af-factory` and `references/status.md` drop "never in core".
- **When.** Implemented before the release `v0.1.0`, so core's first stage move passes the
  gate.
- **Requirements.** No requirement changes. ADR-0054 added its condition to the stage gates
  of FR-26, which FR-31 replaced; FR-31 gives core the same stage mechanics with core's
  stages, so the condition reaches core's stage gates with them. The gates FR-31 names for
  core (`not-in-roadmap`, `issue-parent-mismatch`) are branch gates, and FR-31 names no stage
  gate for products either. FR-04 is unchanged.
- **Implementation:** a core issue of type Task under epic E2 (#182), opened when this ADR is
  accepted:
  - `scripts/factory_status.py` and `scripts/tests/test_factory_status.py`;
  - `af-roadmap` (core section and step 2), `af-factory` and
    `skills/af-factory/references/status.md`;
  - evals of `af-roadmap` and `af-factory` for the gate in core;
  - `docs/tech.md` (the router's description of the gate, today "in a product").

### Consequences
- Good: one rule for products and core; the first release of core shows that the gate and
  its triage work before a pilot meets them.
- Good: findings in core get a due point; #162 is resolved at KM2 → KM3.
- Bad: a core stage move, and with it a release, can wait on a batch of findings.
- Bad: "closed with a reason" can become a rubber stamp in core as in a product (ADR-0054).

### Confirmation
- `scripts/tests/test_factory_status.py`: in core, `gates` holds `deferred-findings` when
  `github.open_deferred` is above zero, and does not when it is zero or `null`.
- Evals: `af-roadmap` refuses a core stage move with an open deferred-findings issue;
  `af-factory` names the gate in core.
- The release `v0.1.0` (T-01, #192): KM2 → KM3 happens only after #162 is resolved.

## Pros and Cons of the Options

### 1. The gate at every core stage move
- Good: no exception to explain; core tests the mechanism; small change to code that exists.
- Bad: a stage move can wait on findings.

### 2. No gate in core
- Good: nothing blocks core's releases.
- Bad: the exception's reason ("core has no stages") is gone; it repeats what ADR-0054 found
  failing, a count nobody acts on.

### 3. Only at stage moves closed by a release tag
- Good: findings are cleared before every release, the moment users of core see them.
- Bad: a second rule to explain and test; KM4 → KM5 is the end of the pilot, where the
  findings of the pilot's fixes matter most.

## More Information
- Grilled with the maintainer on 2026-12-05 (issue #190), each answer the recommended option:
  - the gate holds at core's stage moves too;
  - implemented before `v0.1.0`;
  - this ADR, its acceptance and the implementation in separate pull requests;
  - at the gate KM2 → KM3, both findings of #162 move to US-04 (#195) and #162 closes.
- Accepted by the maintainer on 2026-12-05 ("Akceptuję ADR-0059") after the decision merged
  as `proposed` in #210 (issue #190); acceptance recorded in issue #211.
- Amends ADR-0054 (its sentence "Core has no stages and no gate"); ADR-0054 is not rewritten.
- Related: ADR-0041, ADR-0044, ADR-0054; FR-04, FR-31; roadmap T-02 (#190), T-01 (#192).
