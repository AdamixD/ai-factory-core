# Research: The round kind, scope, escalation and commit on the execution card

No NEEDS CLARIFICATION remained after the grilling; these are the technical choices behind the plan.

## R1. Where the round's kind, scope and escalation come from

- **Decision**: `check_review_record.rounds()` – `Round.lines` already holds the first `Kind:`, `Scope:` and
  `Escalated:` line of each round; `Round.technical` and `counts()` give the review/technical split; `KIND`
  gives `ci` or `base merge`.
- **Rationale**: the gate (CI `Review record`), the review comment and Delivery's `last.round` (#564) already
  read the record this way; one reading keeps the card and the gate in agreement (spec FR-002).
- **Alternatives considered**: a regex in `factory_dashboard.py` – a second parser, rejected by the brief and
  by constitution VI.

## R2. The reason sentence of a technical round

- **Decision**: the text after the match of `KIND` minus its final `\S` (the pattern ends on the first
  character of the sentence), stripped; `None` when `KIND` does not match.
- **Rationale**: `KIND` is the gate's definition of the line's form; taking the rest of the line after it
  needs no new pattern.
- **Alternatives considered**: `split(": ", 2)` – breaks on a colon inside the kind label's dash variants and
  duplicates the grammar.

## R3. Schema version

- **Decision**: stay at schema 2; add five required, nullable properties to the closed `round` object.
- **Rationale**: the contract script and the application ship together (core build, product sync); the
  application checks only `schema === 2`; US-51 (#524) added fields the same way. A document written
  before the change still renders because the application reads missing fields as null.
- **Alternatives considered**: schema 3 – a breaking signal (ADR-0074) with no consumer that breaks.

## R4. Commit link

- **Decision**: `githubUrl(dashboard, "commit", sha)` → `<repository>/commit/<sha>`; `ExternalLink` with
  `mono`, plain text when the URL is unknown (offline local mode).
- **Rationale**: the same helper and link component as the card's other GitHub links; the external-link icon
  is `aria-hidden` and the SHA is the accessible name.
- **Alternatives considered**: a link to the blob of `review.md` at that SHA – it shows the record, not the
  reviewed change.

## R5. Test data and baselines

- **Decision**: keep the synthetic record of the fixture (two review rounds); show #553's shape in a new e2e
  state through `openDashboard`'s document change; unit tests in `Delivery.test.tsx` cover the labels, the
  summary, the links, "–" and a document without the new fields.
- **Rationale**: adding rounds to the synthetic record changes Delivery's means and the merged list, and
  therefore Delivery's baselines (spec SC-004: only the card's baselines change). The e2e document change is
  the pattern the other card states already use (version 1 record, exact cost).
- **Alternatives considered**: a technical and an escalated round in the generated fixture – an escalated
  round needs review round 4, which moves Delivery's mean rounds and its screenshots.

## R6. Wrapping and width

- **Decision**: the Kind and Escalation cells use `whitespace-normal` with a minimum width (as the Work and
  Delivery title cells do); the table keeps the catalogue table's horizontal scroll on narrow screens.
- **Rationale**: table cells are `whitespace-nowrap` by default; a quoted escalation can be a sentence.
