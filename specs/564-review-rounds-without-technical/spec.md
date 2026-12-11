# Feature Specification: Delivery's mean review rounds without technical rounds (#564)

**Feature Branch**: `fix/564-review-rounds-without-technical`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #564 (P2). Delivery's "mean number of review rounds" (FR-37) counts technical
rounds: the dashboard takes the heading number of the last round of a pull request's review record.
ADR-0071 and FR-48 count review rounds apart from technical rounds (`Kind: technical – ci|base
merge: …`), so PR #553 (US-17: review rounds 1–3, a technical round, then review round 4) counts 5
instead of 4, and every pull request with a technical round inflates the mean.

## Clarifications

### Session 2026-12-11 (af-grilling; the coordinator as the maintainer's proxy for E7)

Facts found while grounding: on the record path the dashboard sets a merged pull request's last
round to the heading number of the record's last round and sums it into the window's rounds total;
the merged pull request list on Delivery shows the same number ("round N, verdict"). The review
record check already tells technical rounds apart and counts review rounds per round (ADR-0071);
the dashboard imports it. Spec 237's clarification ("Mean rounds: the last round's number on both
paths") predates ADR-0071. Accepted ADR-0097 (decision 5, "mean rounds from the last round's number")
uses the same words; read with ADR-0071, which counts rounds as review rounds apart from technical
ones, and FR-37 ("the mean number of review rounds"), the last round's number is its number among the
review rounds, so the fix implements ADR-0097 as written and the ADR does not change. Round 1 can never be technical (a technical round follows a round), so
the first-round pass rate is not affected. The end-to-end fixture of the dashboard is static, so no
screen changes.

- Q: What does a pull request's last round hold on the record path? → A: The number of review rounds
  up to and including the last round, technical rounds not counted, computed with the review record
  check's own count (not a second definition). Each round of the execution card keeps its heading
  number. The merged pull request list and the mean both say 4 for #553.
- Q: The lean `Review:` line and the review comment fallbacks? → A: Unchanged: on the lean path the
  round number counts every round (ADR-0071); the review comment carries only the last heading
  number. The technical documentation states the comment fallback's limit.
- Q: Which documents change? → A: The Delivery paragraph of the technical documentation and the
  contract's description of the last round; spec 237 stays untouched (a merged spec directory is
  not edited).
- Q: A requirement, change request or ADR? → A: None; the fix brings the code in line with FR-37
  and ADR-0071; the pull request cites FR-37, FR-48 and ADR-0071.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The mean counts review rounds only (Priority: P1)

The maintainer opens Delivery to judge how many review rounds a pull request needs on average. A
pull request whose record has a technical round (a CI fix or a resolved base merge) counts only its
review rounds, so the mean shows how often the AI review sent work back, not how often CI or the
base branch did.

**Why this priority**: It is the defect: the metric overstates review effort today.

**Independent Test**: Build the Delivery part from a merged pull request whose record has review
rounds 1–3, one technical round and review round 4; it counts 4, and the window's rounds total grows by
4 for it, not 5.

**Acceptance Scenarios**:

1. **Given** a merged pull request whose record has review rounds 1–3, a technical round and then
   review round 4 (headings 1–5), **When** Delivery is built, **Then** its last round is 4 and the
   window's rounds total counts 4 for it.
2. **Given** a merged pull request whose last two rounds are technical after review rounds 1–2
   (headings 1–4), **When** Delivery is built, **Then** its last round is 2.
3. **Given** a merged pull request whose record has no technical round, **When** Delivery is built,
   **Then** its last round equals the heading number of its last round, as before.

---

### User Story 2 - The list and the card stay consistent (Priority: P2)

The maintainer reads the merged pull request list on Delivery and the execution card of one of
them. The list's "round N" agrees with the mean (review rounds), while the card keeps listing every
round under its heading number, technical rounds included.

**Why this priority**: The list and the mean read the same value; the card must not lose rounds.

**Independent Test**: For #553's shape the list row says round 4 and the card's rounds table still
has five rows numbered 1–5.

**Acceptance Scenarios**:

1. **Given** #553's shape, **When** the execution card is built, **Then** its rounds keep the
   heading numbers 1–5, in order, with their verdicts and findings.

---

### Edge Cases

- A record with a malformed `Kind:` line: the round counts as technical, as the review record check
  counts it (it reports the malformed line apart).
- A pull request on the lean path: the `Review:` line's round number is used as before (ADR-0071).
- A pull request with only the review comment: its round number is used as before; it may include
  technical rounds, which the technical documentation says.
- A record with several technical rounds: none of them counts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: On the record path, the dashboard MUST set a merged pull request's last round to the
  number of review rounds up to and including the record's last round, not counting rounds the
  review record check treats as technical (ADR-0071).
- **FR-002**: The dashboard MUST count technical rounds with the review record check's own rule,
  not a second definition.
- **FR-003**: The window's review rounds total and the merged pull request list MUST use that
  count; the mean is the total over the sample size, as before.
- **FR-004**: Each round of the execution card MUST keep its heading number, verdict, date, SHA,
  axes and findings unchanged.
- **FR-005**: The lean line and the review comment fallbacks MUST keep their round numbers
  unchanged; the first-round pass rate MUST stay unchanged.
- **FR-006**: The technical documentation's Delivery paragraph and the contract's description of
  the last round MUST say that technical rounds are not counted and that the comment fallback may
  include them.
- **FR-007**: A regression test MUST cover #553's shape (4, not 5) and a record whose last round is
  technical.

### Key Entities

- **Review round**: a round of a review record with a heading number; a review round or a technical
  round (`Kind:` line).
- **Last round of a pull request**: the review rounds counted up to the record's last round, and the
  last round's verdict.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For a pull request shaped like #553, Delivery counts 4 review rounds, not 5.
- **SC-002**: For every merged pull request without a technical round, the count is unchanged.
- **SC-003**: The execution card of #553 still shows all five rounds under their headings.

## Assumptions

- The review record check's technical-round rule is the authority (FR-48, ADR-0071).
- No visual baseline changes: the screens render the static fixture, whose values do not change.
- The card's display of round kind, scope, escalation and SHA is out of scope (T-88, #565).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #564 | issue body, 2026-12-10 | the defect, the expected count and the test shape |
| FR-37 | docs/requirements/requirements.md, implemented | the mean number of review rounds on Delivery |
| FR-48 | docs/requirements/requirements.md, implemented | technical rounds outside the round count |
| ADR-0071 | accepted | technical rounds are not review rounds; the lean line counts every round |
| ADR-0097 | accepted | Delivery metrics computed by the dashboard contract from the review record |
| #553 | `specs/541-dashboard-in-products/review.md` | the record shape of the regression test |
