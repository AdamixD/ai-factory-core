---
status: accepted
date: 2026-12-08
decision-date: 2026-12-08
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0069 The router names pending decisions without a gate, and new IDs come from open pull requests too

## Context and Problem Statement
Decisions wait unseen and parallel work collides on IDs (#203 Part 2, T-22 #335).
- ADR-0054 merged `proposed` together with its implementation (#150) and waited for the
  maintainer's acceptance without anyone being reminded. The router (`scripts/factory_status.py`,
  ADR-0033) counts `proposed` FR rows but names none, and reads no ADR status; core holds
  15 `proposed` requirement rows on `develop` at `55ee0e0`.
- Parallel branches take the next ADR, FR, CR or roadmap ID from `develop` alone. Union merge
  (ADR-0003) keeps both rows, and CI `Document IDs` sees the duplicate only after the merge
  train updates the second branch; the fix is a renumber of every citation. The suspected case
  ADR-0056 (#166) / ADR-0057 (#172) was traced and was none, but core now runs several sessions
  on parallel branches (E4 tracks).

How does the maintainer see the decisions waiting for them, and how does a session pick an ID
that a parallel pull request has not taken?

## Decision Drivers
- A `proposed` decision must not wait unseen; work must not stop for it either.
- An ID clash is cheapest to avoid before the pull request, not after the train's update.
- Products follow the same rules as core (the router and the script are managed files).

## Considered Options
1. Visibility without a gate, and a script that reads open pull requests.
2. Visibility plus a stage gate while any ADR or requirement row is `proposed`.
3. A gate at `af-pr`: a pull request that adds a `proposed` ADR waits for its acceptance.
4. For IDs, a documented rule only: check open pull requests by hand.

## Decision Outcome
Chosen option: "1", because it shows every pending decision where the next work is chosen and
avoids most ID clashes, without stopping work (the maintainer at the feature grilling of T-22,
2026-12-08).

- **Pending decisions.** `factory_status.py --json` reports `decisions`: the IDs of ADRs whose
  status is `proposed` and of FR and NFR rows whose status is `proposed`. On `develop` the router
  names them beside the next work (`af-adr`, `af-requirements`), in core and in products; they
  never close a gate. `af-pr` lists the ADRs and rows a pull request adds as `proposed` in its
  description (`Waiting for the maintainer: …`), without holding it back. At P0b, when every FR
  row is `proposed`, the router names their acceptance (`af-requirements`) instead of product
  grilling again.
- **New IDs.** `scripts/next_id.py` (managed) prints the next free ADR, FR, NFR, CR, E, US and T
  ID: one above the highest on `origin/develop`, in the working tree and at the head of every open
  pull request. `af-adr`, `af-requirements` and `af-roadmap` take new IDs from it. A branch not
  pushed yet is invisible to it: with parallel sessions, whoever coordinates them allocates the IDs
  of unpushed branches. Union merge and CI `Document IDs` (ADR-0003, NFR-05) stay the last line.

### Consequences
- Good: ADR-0054's case cannot recur unseen; the maintainer sees the backlog of decisions at
  every "what next".
- Good: a second session is offered a different number while the first pull request is open.
- Bad: the list beside the next work is long while many rows stay `proposed` (core: 15).
- Bad: two unpushed branches can still collide; the coordinator or CI catches it.
- Neutral: `next_id.py` needs `gh` for open pull requests; without it it reads `develop` and the
  working tree and says so.

### Confirmation
- `scripts/tests/test_factory_status.py`: `decisions`, the entries beside the next work, no gate,
  the P0b acceptance step on `develop` and on a `docs/` branch.
- `scripts/tests/test_next_id.py`: an open pull request holding the next ADR, registers read at
  pull request heads, offline and failing `gh`.
- `af-factory` evals `en-p0b-accept-rows`, `pl-p0b-docs-branch`.

## Pros and Cons of the Options

### 1. Visibility, and IDs from open pull requests
- Good: nothing stops; every pending decision is named; clashes are found before CI.
- Bad: reminders can be ignored; unpushed branches stay invisible.

### 2. A stage gate on `proposed` decisions
- Good: no stage moves with an open decision.
- Bad: core and products carry many long-lived `proposed` rows; the gate would block stage moves
  for reasons unrelated to the stage.

### 3. A gate at `af-pr`
- Good: no ADR merges without a decision.
- Bad: ADR-0054-style pull requests (a decision and its implementation) wait for the maintainer;
  it slows every decision pull request.

### 4. A documented rule for IDs
- Good: no new script.
- Bad: depends on each session remembering to look; the clash still appears only after the
  train's update.

## More Information
- Related: ADR-0003, ADR-0007, ADR-0033, ADR-0054, NFR-05; #203 Part 2; T-22 (#335).
- Merged as `proposed` in #340 and accepted by the maintainer on 2026-12-08 (#346).
