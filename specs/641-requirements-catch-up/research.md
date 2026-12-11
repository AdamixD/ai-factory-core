# Research: af-requirements catch-up (#641)

## D1 – Who may set the rows `implemented`

- **Decision**: the agent, without a maintainer instruction; a worker too.
- **Rationale**: step 6 gates only `accepted`, `verified`, `deprecated` and a change request's decision
  ("Approval and workers", core ADR-0100). The rows are `accepted` already, and FR-47 requires `implemented` once
  every item citing them has ended; the evidence on `develop` is what keeps the status honest, as in the case
  "accepted after implementation" (core #354).
- **Alternatives considered**: a maintainer's confirmation per catch-up (report-service #66 offered it) – it adds
  a gate to a status the skill never gated and blocks every sync on a human for a mechanical step.

## D2 – What counts as evidence, and what a gap does

- **Decision**: per row, every roadmap item citing it with its state; per `done` item, its merged pull request into
  `develop` (`gh pr list --state merged --base develop`, or the item's issue's closing pull request) and the spec
  directory on `develop` when the item took the full path; `dropped` items need nothing. A `done` item without a
  merged pull request leaves the row `accepted`; the agent names the gap and what settles it (the pull request, or
  correcting the item through `af-roadmap`).
- **Rationale**: these are the guard's own inputs (rule 13 reads items and their states), and report-service #67
  listed exactly this (item, state, pull request). Requiring a spec directory for every item would refuse items
  done on the lean path (report-service T-01, #15).
- **Alternatives considered**: the pull request alone without the items (does not show that every citing item
  ended); a spec citing the row (not every item has a spec).

## D3 – One pull request, and where it goes in a sync

- **Decision**: after a sync that brings the guard, one documentation-only pull request (the lean path in a
  product: a Task issue, `docs/<issue>-<slug>`) sets every such row; it is a required product change of the sync
  and merges before it, checked with the release's `check_roadmap.py` taken from the sync branch. Outside a sync,
  the pull request that ends the last item sets the row in place.
- **Rationale**: the sync pull request must stay within the sync's files, or it loses the exemption of ADR-0064;
  the runbook's "Required product changes" already describes this order (#299), and report-service #67 followed it.
  One pull request because the guard names all rows at once and the evidence list is one table.
- **Alternatives considered**: one pull request per row (17 pull requests for report-service, no gain); the rows
  in the sync pull request (ends the exemption); changing `factory sync` to list the rows under "Required product
  changes" automatically (a code change beyond the bug; the failing check names the rows already).

## D4 – How to test the skill text

- **Decision**: an eval `en-catch-up-after-sync` on a new fixture state `p1-done-catch-up`: `p1-done` plus FR-09
  (accepted, cited by T-05 `done` with a merged pull request and T-07 `dropped`), FR-10 (accepted, cited by T-06
  `done` whose pull request is missing from the stub) and FR-11 (proposed, cited by T-05). The guard fails on FR-09
  and FR-10; afterwards only on FR-10.
- **Rationale**: it exercises the three rules of the case (set with evidence, a gap stays, `proposed` untouched)
  on the stub the other `af-requirements` evals use; no product repository is needed.
- **Alternatives considered**: an eval on a copy of report-service (heavy, private data); no eval (the bug was a
  missing case that no eval covered).
