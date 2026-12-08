---
status: accepted
date: 2026-12-05
decision-date: 2026-12-05
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0041
---
# ADR-0056 User-visible defects at least P1, and narrow review rounds after the third

## Context and Problem Statement
ADR-0041 bounds a review: delta rounds, a stop rule, at most three rounds, P2 and
P3 findings deferred to one issue per pull request. ADR-0054 holds the deferred
findings at the product's stage gate. The formula-maker pilot (vault task
F1.11, AdamixD/ai-factory-formula-maker `develop` @ `aebb989`) ran 19 pull
requests under both: 13 with a review, 47 rounds, 3.6 rounds per reviewed pull
request. Two things did not hold.

**Defects deferred as remarks.** Two deferred findings came back as defects at
the prototype acceptance and were fixed in the product's T-03 (its #46):
- `specs/014-formula-editor/review.md` R7-1, P2, axis `ui`, pattern
  `text-overflow`: the line dialog's content runs about 16 px past the card and
  clips the button "Dodaj surowiec". It was already in the round 6 baseline.
- `specs/020-version-approval/review.md` R3-3, P2, axis `ui`, heuristic 4 and
  UX-FILTER-02: a version with a pending deviation request is missing from the
  list filter "W toku".

Both are delivered behaviour that a user sees as broken. Neither was graded as
such, for two reasons:
- R7-1 came from a pattern. `skills/af-code-review/references/axis-ui.md` caps
  findings from the patterns and heuristics (step 5) and from the Vercel
  guidelines (step 6) at P2.
- R3-3 also cited UX-FILTER-02, so steps 1–2 already allowed P1. It was
  misgraded rather than capped.

The rules grade a finding by the rule it cites, not by what the user sees. A P2
may be deferred (ADR-0041), so both reached the stage gate (ADR-0054) instead of
being fixed in their pull requests.

**More than three rounds.** The limit was passed in 4 of 13 reviewed pull
requests: `014` took 8 rounds with 5 `Escalated:` lines, `006` and `011` took
5, `020` took 4. In `014`, rounds 7 and 8 ran after a round that passed,
because commits fixing P2 findings and baselines needed a delta round
(ADR-0030, ADR-0041). In the escalations the product owner wrote the same rule by hand
each time: the next round reviews only the fixes, only an error in those
changes blocks, new P2 and P3 findings go to the deferred issue (`014` rounds 4,
5 and 8; `020` round 4).

How is a defect that the user can see graded, where may it go when it is not
fixed in the pull request, and what does a round after the third review?

## Decision Drivers
- A defect the user sees must not wait for the stage gate as a remark.
- Severity stays the reviewer's judgement; the gate checks only what the record
  states (ADR-0010, ADR-0041), without network access.
- Fixing remarks late in a long review brings new rounds and regressions
  (ADR-0041: two of five late P1 findings were regressions from P2 or P3 fixes).
- The maintainer is asked once per long review, not once per round.

## Considered Options
1. A severity floor of P1 for user-visible defects, a status `bug: #<issue>`
   for P1, and narrow rounds after the third under one escalation up to round 5
2. Severities unchanged; every deferred finding that is a user-visible defect
   gets its own Bug at once (ADR-0034) instead of a row in the deferred issue
3. No change: the stage gate of ADR-0054 already caught both defects
4. Raise the limit to four rounds without escalation; rounds unchanged otherwise

## Decision Outcome
Chosen option: "1", because a defect the user sees is fixed or tracked as a bug
in its own pull request, and a long review ends by a rule the maintainer
approves once.

This ADR refines ADR-0041 (statuses, rounds, gate) and the severities of
`af-code-review`. It applies in core and in products.

### User-visible defects
- **Definition.** A finding is a user-visible defect when delivered behaviour
  of this story or an earlier one breaks an FR, an NFR, an acceptance criterion
  or a UX MUST rule, in a way its user can observe. In a product the user is
  the person using the screen or the API. In core it is the product team using
  a script, a skill or a check.
- **Not a defect.** A gap that a later roadmap item plans (a user story or a
  task of `docs/roadmap.md`) is not a defect. The reviewer cites that item, and
  the finding keeps its severity.
- **Severity.** A user-visible defect is at least P1, whatever reference found
  it: a pattern, a heuristic or a guideline of `axis-ui.md` steps 5 and 6
  included. The severity table still makes it P0 when it breaks a MUST rule or
  an acceptance criterion. A P1 cannot be deferred (ADR-0041), so it is fixed,
  overridden, or moved to a Bug (below).

### Status `bug: #<issue>`
- A P1 finding may end as `bug: #<issue>: <the maintainer's or product owner's
  words, verbatim>`. The language exception of ADR-0037 covers the words, as
  for `overridden:` and `Escalated:`.
- `af-code-review` asks for that yes and does not assume it. The issue has the
  type Bug and goes through `af-triage` (ADR-0034), so the router lists it as
  an open bug at once.
- P0 findings cannot use it: a P0 is fixed or overridden. P2 and P3 keep
  `deferred: #<issue>`. A finding moved later from the deferred issue to a Bug
  at the stage gate stays as ADR-0054 describes it ("moved to #N").

### Narrow rounds after the third
- **After round 3.** Whatever round 3's verdict, the author commits only fixes
  of open P0 and P1 findings. Remaining P2 and P3 findings are not fixed (P2
  deferred, P3 deferred or left open), so a passing round 3 ends the review.
- **Escalation.** A round 4 runs only when round 3 is `blocked`, or when a
  commit after a passing round 3 still changes more than the record (ADR-0030,
  ADR-0041).
  In both cases `af-code-review` stops and asks the maintainer, as in ADR-0041.
  A yes allows narrow rounds up to round 5: round 4 carries `Escalated:`, round 5
  needs no new one. Every round after the fifth needs its own `Escalated:`.
- **Scope.** Every round after the third is narrow and records `Scope: narrow`.
  It reviews the delta from the previous round's SHA, with the previous
  findings, as ADR-0041 states. In addition:
  - only a P0 or P1 in lines the delta changes blocks, plus a new P0 anywhere
    (ADR-0041);
  - a new P2 or P3 finding is not fixed in this pull request: it ends as
    `deferred: #<issue>` (or, for a P3, `open`);
  - a passing narrow round ends the review without a confirming round, since
    no remark is fixed after round 3.
- **Axes.** As for any round after the first (ADR-0041): `spec`, `standards`
  and the axes the delta's file classes require.

### Gate (`Review record`)
In addition to ADR-0041, the check fails when:
- a round after the third lacks `Scope: narrow`;
- round 4, or any round after the fifth, lacks `Escalated:` (ADR-0041 required
  it on every round after the third);
- a `bug:` status is on a finding that is not P1, names no issue, or has no
  words after the issue number;
- a round after the third has a P2 finding with a status other than
  `deferred: #<issue>`, or a P3 finding with a status other than
  `deferred: #<issue>` or `open`.

The check does not grade severity and does not read the issue's type (no
network). `af-pr` checks that every `bug:` issue exists and has the type Bug.

### Consequences
- Good: a clipped control or a filter that loses a record blocks its pull
  request or opens a Bug the router shows. Neither waits as a remark for the
  stage gate. On the pilot both findings would have been P1 in `014` and `020`.
- Good: one escalation covers rounds 4 and 5. On the pilot `014` would have
  needed two escalations instead of five, and no round after a pass. No fix of
  a remark after round 3 means no regression from it.
- Good: the product owner's hand-written rule becomes the default, with a
  format the gate checks.
- Bad: more P1 findings, so more fixes or Bugs per pull request. The line
  between a defect and a planned gap is the reviewer's judgement; a later
  roadmap item must be cited.
- Bad: a narrow round can leave a new P1 outside the delta to a later pull
  request. Only a P0 there blocks.
- Bad: two more record lines and rules in `check_review_record.py` and
  `review_summary.py`.

### Confirmation
- `scripts/tests/test_check_review_record.py`: one case per gate rule above,
  including a round 5 without `Escalated:` (passes), a round 6 without it
  (fails), and `bug:` on a P2 (fails).
- Evals of `af-code-review`: the two pilot findings (`014` R7-1 as
  `text-overflow`, `020` R3-3 as a missing filter match) graded at least P1; a
  gap planned by a later roadmap item graded as before; a narrow round that
  defers a new P2; the question for `bug:`.
- An eval of `af-pr`: a `bug:` issue without the type Bug is refused.
- The implementing feature updates `af-code-review` (the severity table and
  `references/axis-ui.md` steps 5 and 6, rounds, statuses),
  `references/review-record.md`, `af-pr`, `check_review_record.py` and
  `review_summary.py`. It updates FR-25 through `af-requirements`.
- The next product pilot (vault task F3.2) counts rounds per pull request,
  escalations, and deferred findings that come back as defects.

## Pros and Cons of the Options

### 1. Severity floor, `bug:` status, narrow rounds under one escalation
- Good: defects are fixed or tracked in their pull request; long reviews end by
  rule; one question to the maintainer for two extra rounds.
- Bad: more P1 findings; a judgement line between defect and planned gap; more
  record format.

### 2. Severities unchanged, a Bug at once for each deferred user-visible defect
- Good: no new severity rule; the router shows the defect at once.
- Bad: the pull request still merges with a known defect, decided by the
  author alone; it changes nothing about long reviews.

### 3. No change
- Good: no work; the stage gate of ADR-0054 did catch both defects.
- Bad: they reached the product owner's acceptance, the baselines and a
  separate fix task; reviews still pass three rounds with an escalation per
  round.

### 4. Four rounds without escalation
- Good: fewer stops for the maintainer.
- Bad: it raises the cost of every long review without changing what a late
  round reviews; `014` would still have needed four escalations.

## More Information
- Refines ADR-0041 (statuses, rounds, gate) and the severities of
  `af-code-review` (ADR-0030, ADR-0037). Supersedes neither. Consistent with
  ADR-0054 (the stage gate stays).
- Cites ADR-0010, ADR-0034, ADR-0040, FR-25.
- Issue #165 (this decision). Evidence from the formula-maker pilot metrics
  (vault task F1.11, 2026-12-05). In a grilling session on 2026-12-05 the
  maintainer chose option 1 and answered each of its questions as the pull
  request records them.
- Accepted by the maintainer on 2026-12-05 ("Akceptuję ADR-0056") after the decision merged as
  `proposed` in #166 (issue #165); acceptance recorded in issue #169.
