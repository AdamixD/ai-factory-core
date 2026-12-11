# Research: Delivery's mean review rounds without technical rounds

## R1. Where the technical-round rule lives

- **Decision**: reuse `check_review_record.counts(rounds)` (review rounds and technical rounds up to
  each round) and its `Round.technical` (a round with a `Kind:` line, malformed or not).
- **Rationale**: the dashboard already imports the module as `review_rules` and parses rounds with
  `review_rules.rounds`; `counts` is the function the gate itself uses for `Scope: narrow` and
  `Escalated:` (ADR-0071), so the dashboard and CI agree on every record. `scripts/ci/record_rules.py`
  (T-82, #573) holds the execution-record rules, not the review-round parser.
- **Alternatives considered**: matching `KIND` in the dashboard – a second definition, and it would
  count a malformed `Kind:` line as a review round where the gate counts it technical; adding a
  `technical` flag to each `review.rounds` item – a contract change that belongs to T-88 (#565).

## R2. Which value `last.round` holds

- **Decision**: on the record path, the review rounds counted up to and including the last round
  (`counts(found)[-1][0]`); the verdict stays the last round's.
- **Rationale**: the grilling's Q1 (coordinator as the maintainer's proxy, 2026-12-11): one field,
  one meaning; the mean and the merged pull request list both read it. The heading stays in
  `review.rounds[].number` for the card.
- **Alternatives considered**: a new field beside a heading-valued `last.round` – a schema change for
  no reader that needs the heading there (rejected at grilling).

## R3. Fallbacks and the first-round pass

- **Decision**: unchanged. The lean line counts every round (ADR-0071); the review comment names only
  the last round's heading. `first_pass` reads round 1, which is never technical (a technical round
  follows a round, `check_review_record.technical_problems`).
- **Rationale**: grilling Q2; nothing in those sources separates technical rounds.

## R4. Visual baselines

- **Decision**: none. The e2e screens render `dashboard/src/test/dashboard.fixture.json`, which this
  change does not alter, and the application code is unchanged.
