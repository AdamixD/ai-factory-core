---
status: proposed
date: 2026-12-12
decision-date:
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0097
---
# ADR-0115 Each delivery window carries its previous window, and each measure a declared direction

## Context and Problem Statement
ADR-0097 makes the dashboard contract (`scripts/factory_dashboard.py`, `dashboard.json` schema 2) compute the
delivery metrics of each window – since the latest release, 1, 7, 30 and 90 days (CR-030) – and the page only render
them; a missing value is `null`, never 0. Delivery shows each window's numbers, but not whether they got better: the
dashboard review of 2026-12-11 (#643, T-100) asked for the trend. The open deferred-findings issues are listed
without their weight, although each issue's body holds a findings table with a Severity column (`af-pr`).

A trend needs the same measures for an earlier period, and someone must say whether up or down is better for each
measure. Where are the earlier values computed, what is the earlier period, who declares the direction, and where do
the findings' severities come from?

## Decision Drivers
- ADR-0097: the contract computes, the page renders; a missing value stays `null` with its reason.
- One definition per measure: the earlier values must be computed exactly as the current ones.
- The window list and its selector stay with T-90 (#577, CR-030): the comparison must work for any window.
- No status by colour alone (ADR-0036 E10); colour only for an exception (ADR-0113).
- `dashboard.json` stays schema 2: older documents must still be read.

## Considered Options
1. The contract writes a previous window of the same length per window; the page declares each measure's direction
   and compares; the contract counts each deferred issue's findings per severity from its body.
2. The page computes the previous window from the pull request facts in the document.
3. The contract writes the comparison itself (change and verdict) per measure.
4. A fixed calendar comparison (this month against last month) instead of the window before.

## Decision Outcome
Chosen option: "1", because it keeps each measure's definition in one place (the contract, ADR-0097) while the
judgement of better or worse, a presentation rule, stays in the page (the maintainer, 2026-12-11, #643).

- **Previous window**: every window with a start gets `previous`, the window of the same length right before it,
  `(start − seconds, start]`, with `start`, `end`, `seconds` and the measures `merges`, `releases`, `lead_time`,
  `restore`, `change_failure` and `review`, computed by the same function as the window itself. It has no `id`,
  `release` or `cost`. A window without a start (no release tag) has `previous: null`. A previous window that starts
  before the history's first merge – the history does not cover all of it – has `merges`, `releases` and every part
  of `review` `null`: no data, never 0 or a partial count; its medians keep their own `n`.
- **Direction**: the page declares per measure which way is better – up for merges, releases and first-round pass;
  down for lead time, change failure rate, time to restore, mean review rounds and P0/P1 findings per pull request.
  The cost and the deferred findings are not compared, nor the releases of the "since the latest release" window,
  whose tile shows the tag. A comparison is better, worse, no change, or none with its reason (no previous window,
  unknown, no sample, unavailable); better is drawn in the success colour, worse in the destructive colour, always
  with the change, a word and the previous value.
- **Findings per severity**: each `github.deferred` entry carries `findings`, the count of rows per severity P0–P3
  in its body's findings table (the Severity column found by its header), or `null` when no row counts; bug entries
  carry none.
- The fields are additive: `dashboard.json` stays schema 2, and the application reads a missing field as `null`.

### Consequences
- Good: every window, T-90's included, compares without a new rule; the earlier values cannot drift from the
  current ones; the Findings register shows which deferred issues are urgent.
- Good: the direction table is one small, tested map in `dashboard/src/domain/delivery.ts`.
- Bad: the collector computes each window twice; the document grows by one previous window per window.
- Bad: a previous window that reaches before the newest GitHub data (the newest pull requests only) has smaller
  samples; its medians say so through `n`, and none compares from a missing value.
- Bad: the open-issue read adds the issue bodies (up to 200 issues).

### Confirmation
`scripts/tests/test_factory_dashboard.py` (the previous windows' bounds and measures, `null` before the history,
the severity counts), the schema check (`dashboard/scripts/check-contract.mjs`, `dashboard/dashboard.schema.json`),
and the unit tests of `compare`, `DIRECTIONS` and `dailySeries` in `dashboard/src/domain/delivery.test.ts`; the
`ui` review axis checks that no comparison is told by colour alone.

## Pros and Cons of the Options

### 1. Previous window in the contract, direction in the page, severities from the issue body
- Good: one definition per measure (ADR-0097); works for every window; additive.
- Bad: a larger document and a second computation per window.

### 2. The page computes the previous window
- Good: no contract change.
- Bad: duplicates the contract's rules in TypeScript (medians, Bugs, fixes), against ADR-0097; the document lists
  only the facts the page needs, not every issue.

### 3. The contract writes the comparison
- Good: the page only draws.
- Bad: puts a presentation rule (which direction is better, what counts as no change) into the contract; a change
  of wording or direction changes the contract.

### 4. Calendar periods
- Good: familiar ("this month").
- Bad: does not fit the 1- and 7-day windows or the release window; a calendar month compares unequal lengths.

## More Information
- Refines ADR-0097; follows ADR-0062 (the contract), ADR-0113 (the colour budget), ADR-0036 E10.
- Related: FR-37, CR-030, T-90 (#577), T-100 (#643); spec `specs/643-alarms-status-semantics/`.
