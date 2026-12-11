# Feature Specification: The round kind, scope, escalation and commit on the execution card (#565)

**Feature Branch**: `feat/565-round-kind-on-execution-card`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task T-88 (#565, epic E7 #379, v0.4.0). The execution card's Review table shows only the
heading number, date, verdict and P0–P3 of each round of a pull request's review record, so a
technical round after a pass reads as a review round that blocked after a pass. Pull request #553
read "round 3 pass, round 4 blocked": round 4 was a technical round (`Kind: technical – ci`), and
round 5 was review round 4, escalated with the maintainer's words. Show each round's kind, scope,
escalation and commit, and number the review rounds apart from the technical ones.

## Clarifications

### Session 2026-12-11 (af-grilling; the coordinator as the maintainer's proxy for E7)

Facts found while grounding (develop `78a43809`): the dashboard reads every round of the review
record with the review record check's own parser, which already holds each round's `Kind:`,
`Scope:` and `Escalated:` lines and counts review rounds apart from technical rounds (ADR-0071);
the dashboard drops those lines. The commit of each round is in the dashboard data but not shown.
The dashboard application checks only the document's schema version, not its shape, and the
generator and the application always ship together. FR-37 names only "the review rounds with their
verdicts and P0–P3 findings" for the card, so the card meets it to the letter: showing more is a
change request on FR-37. CR-025 (proposed) and T-90 (#577) also edit FR-37's row.

- Q: Does the dashboard document's schema change? → A: It stays version 2, additively. Each round
  gains five fields, always written and empty when absent: its review-round number (empty for a
  technical round), its kind (empty for a review round; CI, base merge, or "technical" for a
  `Kind:` line the review gate rejects), the reason sentence of a technical round, its scope and its
  escalation. The application reads a missing field as empty. The review record check's parser is
  reused; no second parser.
- Q: How are rounds numbered on the card? → A: The card keeps the heading number in a "Round"
  column (it matches the review record and the review comment) and adds a "Kind" column: "Review
  round N", "Technical – CI" or "Technical – base merge".
- Q: Does the card show why a technical round ran? → A: Yes: the reason sentence of its `Kind:`
  line, verbatim, under the kind label in the same cell.
- Q: What does the Scope column show? → A: "narrow" (translated) for `Scope: narrow`, any other value
  verbatim, and "–" when the round has no `Scope:` line; the card infers no "full" scope.
- Q: What does the Escalation column show? → A: The `Escalated:` text verbatim, not translated
  (ADR-0037), and "–" without one; the cell wraps.
- Q: How is the commit shown? → A: Its short form (7 characters) in a monospace font, linked to the
  commit when the repository's URL is known, plain text otherwise.
- Q: Is there a summary above the table? → A: Yes, on the review record path: "N review rounds, M
  technical rounds", from the same count (the review count equals Delivery's last round after #564).
- Q: What happens on the lean path and the review comment fallback, and on other pages? → A: They
  keep their one-line summary; Delivery's list and the Work and Branch pages do not change.
- Q: How is FR-37 changed? → A: By change request CR-026 (type change, FR-37, status proposed),
  following CR-008 and CR-025: FR-37 is amended in place when the request is accepted, and its
  Impact names CR-025 and T-90 (#577) as other edits of the row. FR-37's wording does not change in
  this pull request, its acceptance is not a merge gate, and FR-37 stays implemented; on acceptance,
  a status pull request applies CR-026 to FR-37, with this pull request as the evidence (see the update below).
- Q: Which documents and screens change? → A: The technical documentation (the execution card
  sentence and the contract's round fields); the `ui` review axis with new visual baselines from CI
  for the execution card; the application's test data gets one technical round and one escalated
  round so the baselines show them.

### Update 2026-12-11 (the coordinator as the maintainer's proxy for E7)

- Q: How is CR-026 applied now that the maintainer accepted CR-025 and #589 amends FR-37 with the agents'
  cost? → A: On its own acceptance, on top of FR-37 as #589 leaves it, not together with CR-025. Its wording
  replaces the clause "the review rounds with their verdicts and P0–P3 findings", which #589 does not change.
  Everything else from the grilling stands.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A technical round reads as a technical round (Priority: P1)

The maintainer opens the execution card of a merged pull request whose review passed in review
round 3, then had a technical round for a CI fix. The card shows that round as "Technical – CI"
with its reason, so it no longer reads as a review that went on after a pass, and the next review
round is labelled "Review round 4" although its heading is 5.

**Why this priority**: It is the confusion the task removes (#553).

**Independent Test**: Build the dashboard from a review record shaped like #553's (review rounds
1–3, a technical round for CI, review round 4) and open its execution card: the Kind column reads
Review round 1, 2, 3, Technical – CI with its reason, Review round 4.

**Acceptance Scenarios**:

1. **Given** a review record with review rounds 1–3, a technical round `Kind: technical – ci: <reason>`
   and a fourth review round (headings 1–5), **When** the execution card is shown, **Then** each row
   keeps its heading number and the Kind column reads "Review round 1", "Review round 2", "Review
   round 3", "Technical – CI" with the reason verbatim beneath it, and "Review round 4".
2. **Given** a technical round recorded as `Kind: technical – base merge: <reason>`, **When** the card
   is shown, **Then** its kind reads "Technical – base merge" with the reason.
3. **Given** a `Kind:` line in a form the review gate rejects, **When** the card is shown, **Then** the
   round reads "Technical" (its kind is not guessed) and is not counted as a review round.
4. **Given** the card on the review record path, **When** it is shown, **Then** a line above the table
   says how many review rounds and how many technical rounds the record has ("4 review rounds, 1
   technical round" for #553's shape).

---

### User Story 2 - Scope, escalation and commit are visible (Priority: P2)

The maintainer checks whether a late round was narrow, which words escalated it and which commit it
reviewed, without opening the review record.

**Why this priority**: It completes the round's story; the kind alone already removes the confusion.

**Independent Test**: Open the card of a record whose review round 4 has `Scope: narrow` and
`Escalated: 1. Zgoda`: the row shows "narrow", "1. Zgoda" verbatim and the short commit linked to
the repository.

**Acceptance Scenarios**:

1. **Given** a round with `Scope: narrow`, **When** the card is shown, **Then** its Scope cell reads
   "narrow" in the card's language; a round without a `Scope:` line reads "–".
2. **Given** a round with `Escalated: <words>`, **When** the card is shown, **Then** its Escalation cell
   shows the words exactly as recorded, in their language, wrapping if long; a round without one
   reads "–".
3. **Given** a known repository URL, **When** the card is shown, **Then** each round's commit shows its
   7-character short form linked to that commit; without a URL it is plain text.

---

### User Story 3 - Other review sources and pages stay as they are (Priority: P3)

A pull request reviewed on the lean path (one `Review:` line) or known only from its review comment
keeps its one-line summary on the card; Delivery's list and the Work and Branch pages are unchanged.

**Why this priority**: A guard against regressions; nothing new to show there.

**Independent Test**: The card of a lean-path pull request shows the same summary as before and no
table.

**Acceptance Scenarios**:

1. **Given** a pull request with a lean `Review:` line, **When** its card is shown, **Then** it shows the
   lean summary only, as before.
2. **Given** a dashboard document written before this change (rounds without the new fields),
   **When** the card is shown, **Then** each round reads as a review round without scope, escalation
   or reason, and nothing fails.

### Edge Cases

- A record whose round 1 carries a `Kind:` line (the gate rejects it): it reads as technical and is
  not counted, consistent with the gate's own count.
- Two technical rounds in a row (CI, then base merge): each is labelled with its own kind; the next
  review round keeps the review count.
- An escalation on a technical round (the third technical round, ADR-0071): its text is shown like
  any other escalation.
- An `Escalated:` or `Scope:` line with nothing after the colon: treated as absent ("–").
- A long escalation (a quoted sentence): the cell wraps; the table keeps its width on narrow screens
  by scrolling as other tables do.
- A record without any technical round: the Kind column reads "Review round N" equal to the heading
  number on every row, and the summary reports 0 technical rounds.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The dashboard document MUST give every round of a review record its review-round
  number (empty for a technical round), its kind (empty for a review round; CI, base merge, or
  technical when the `Kind:` line's form is not recognised), the reason sentence of a technical
  round, its scope and its escalation text, each verbatim from the record and empty when absent;
  the document keeps schema version 2.
- **FR-002**: The kind, the review-round number and the technical count MUST follow the review
  record check's own reading of the record (ADR-0071), so the card, the gate and Delivery agree.
- **FR-003**: The execution card's Review table MUST show, per round: the heading number, the kind
  ("Review round N", "Technical – CI", "Technical – base merge" or "Technical") with a technical
  round's reason beneath, the date, the verdict, the scope, the escalation, the commit and P0–P3.
- **FR-004**: The scope MUST read "narrow" in the card's language for `Scope: narrow`, any other
  value verbatim, and "–" when absent.
- **FR-005**: The escalation MUST be shown verbatim, untranslated (ADR-0037), and "–" when absent.
- **FR-006**: The commit MUST be shown in its 7-character short form, linked to the commit when the
  repository URL is known.
- **FR-007**: On the review record path the card MUST show a summary of the number of review rounds
  and of technical rounds above the table.
- **FR-008**: The lean-line and review-comment summaries, Delivery's list and the Work and Branch
  pages MUST stay unchanged; a document without the new fields MUST still render.
- **FR-009**: The change request CR-026 MUST be recorded as proposed, saying FR-37 is amended in
  place on acceptance, on top of CR-025's wording (#589), and naming T-90 (#577) as another edit of
  FR-37; FR-37's text and status MUST NOT change in this pull request.
- **FR-010**: The technical documentation MUST describe the new round fields of the contract and the
  card's new columns.

### Key Entities *(include if feature involves data)*

- **Round of a review record**: a `## Round N – date – sha` section of `review.md` with its axes,
  verdict and findings, and optionally a kind (technical: CI or base merge, with a reason), a scope
  and an escalation.
- **Review round / technical round**: a round counts as a review round unless it has a `Kind:` line
  (ADR-0071); review rounds are numbered among themselves.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For #553's shape the card shows four review rounds and one technical round, and no row
  reads as a review round after the passing review round 3 except "Review round 4".
- **SC-002**: Every round of every review record on develop gets the same review/technical split on
  the card as the review gate computes (zero disagreements in the tests).
- **SC-003**: A reader finds a round's scope, escalation and commit on the card without opening the
  review record (all three visible in the row).
- **SC-004**: No other page's screenshot changes; only the execution card baselines change.

## Assumptions

- Generator and application ship together (core build, product sync), so additive required fields
  in schema 2 break no consumer; an older document still renders.
- The review gate keeps rejecting malformed `Kind:` lines on merged work, so "Technical" without a
  kind appears only in local, unmerged records.
- The card's language follows the dashboard's language setting (Polish and English texts).
- The visual baselines are rendered in the pinned container for the review and confirmed by the branch's first CI
  run; CI's images replace them when it reports a difference (the clarification's "from CI").

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #565 | issue body, 2026-12-10 | scope: kind, scope, escalation, SHA; numbering apart |
| FR-37 | `docs/requirements/requirements.md`, implemented | the execution card's review rounds |
| FR-48 | `docs/requirements/requirements.md`, implemented | technical rounds outside the round limit |
| ADR-0071 | accepted | `Kind: technical – ci\|base merge`, review rounds counted apart |
| ADR-0041 | accepted | review rounds, escalation |
| ADR-0056 | accepted | `Scope: narrow`, `Escalated:` after round 3 |
| ADR-0037 | accepted | escalation words verbatim; `ui` axis and baselines |
| ADR-0076 | accepted, rule 13 | FR-37 stays implemented with its current wording |
| ADR-0097 | accepted | delivery data computed by the dashboard contract from the review record |
| CR-025 | `docs/requirements/changes.md`, accepted 2026-12-11 (#589) | FR-37's wording CR-026 amends |
| #577 | T-90 | a later edit of FR-37 (windows) |
| #564 | PR #581, develop `78a43809` | review-round count reused (`last.round`) |
