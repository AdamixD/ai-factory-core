# Implementation Plan: User-visible defects at least P1, and narrow review rounds after the third

**Branch**: `feat/170-defects-p1-narrow-rounds` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

## Summary

`af-code-review` grades a user-visible defect at least P1 (lifting the P2 cap of
`axis-ui.md` steps 5–6), offers the status `bug: #<issue>: <words>` for a P1 on the
maintainer's yes, and runs narrow rounds after the third under one escalation for rounds 4
and 5. CI `Review record` checks the new record rules, CI `Review summary` shows the scope
and the bugs, `af-pr` refuses a `bug:` issue that is not a Bug. FR-25 is replaced through a
change request (CR-004 → FR-30). Script tests and six evals prove it.

## Technical Context

- `scripts/ci/check_review_record.py`: `rounds()` collects the named lines `Axes`,
  `Reviewers`, `Verdict`, `Escalated`; `parse_findings()` validates statuses; `round_problems()`
  holds the per-round and cross-round rules; `MAX_ROUNDS = 3` drives the escalation rule on
  both paths; `check_lean()` handles the description. `open_blocking()` (used by
  `factory_status.py`) counts only `open` P0/P1, so a `bug:` P1 is not blocking there without
  change.
- `scripts/ci/review_summary.py` renders the last round, the settled rows of earlier rounds
  (`overridden:`, `deferred:`) and the lean line.
- Tests: `scripts/tests/test_check_review_record.py` builds git repositories with
  `round_text(...)` (keyword `extra` puts lines before `Axes:`); `test_review_summary.py`
  renders records.
- Evals: `skills/af-code-review/evals/fixture.py` builds products from the `af-roadmap`
  fixture (P3) with a `gh` stub that supports `issue view --json issueType`; states `round3`
  (three blocked rounds on one carried P1) and `blocked` exist; the catalogue state
  `ui-defects` shows how a page, a route and an end-to-end test are seeded.
- The react template's reference list is `TasksPage.tsx` (data table in client mode with
  faceted filters); the product's mocks hold five raw materials with five functions.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. `docs/` is the living state | Pass – `docs/tech.md`, `AGENTS.md`, the register (CR-004, FR-30) in this pull request |
| III. Stable IDs | Pass – CR-004 and FR-30 are the next free IDs on `develop` |
| VI. Guardrails are checks | Pass – the record rules are checked by CI and tested; severity stays judgement (ADR-0010 L4) |
| VIII. English | Pass (the `pl-` eval prompt and the quoted words are Polish as data, ADR-0037) |

## Design

1. **`check_review_record.py`**:
   - constants `NARROW_AFTER = 3` (rounds after it are narrow) and `ESCALATION_COVERS = 5`
     (one `Escalated:` covers rounds 4–5); `needs_escalation(n) = n == 4 or n > 5`;
   - `BUG = ^bug:(.*)$` with the strict form `^bug: #([1-9]\d*):\s*(\S.*)$`; in
     `parse_findings` a `bug:` status is valid only in the strict form (else "names no issue"
     or "has no words after the issue number") and only on a P1 ("a bug: status is only for a
     P1 finding (ADR-0056)");
   - `rounds()` also collects `Scope`; a round after the third needs exactly `Scope: narrow`;
     round 4 and rounds after the fifth need `Escalated:` (the message names ADR-0056);
   - a round after the third: a P2 whose status is not `deferred: #<issue>`, a P3 whose status
     is neither that nor `open`, fails;
   - the last round blocked: passes when each P0 is overridden and each P1 overridden or
     `bug:`;
   - lean path: `Scope: narrow` for round > 3 and `Escalated:` by `needs_escalation`, a blocked
     lean review accepts a `bug:` P1;
   - the module docstring lists the new rules.
2. **`review_summary.py`**: the record line adds `· scope narrow` when the last round has
   `Scope: narrow`; the settled rows of earlier rounds include `bug:` (heading "Overridden,
   deferred or moved to a bug in earlier rounds"); a line `Moved to bugs: #N (R4-1), …` over
   all rounds when any; the lean record line adds the scope when the description has it.
3. **Tests**: `test_check_review_record.py` – one case per rule: `Scope: narrow` missing or
   wrong after round 3; rounds 4/5/6 escalation (round 5 without passes, round 6 without fails,
   round 4 without fails); `bug:` on P2, without issue, without words; a narrow round with P2
   `open`, P2 `carried:`, P3 `open` (passes), P3 `fixed in` (fails); a blocked last round with a
   `bug:` P1 passes and with a `bug:` P0 fails; lean: round 4 needs `Scope: narrow`, round 5
   needs no new `Escalated:`, blocked with a `bug:` P1 passes. The existing round-4 tests gain
   `Scope: narrow`. `test_review_summary.py`: scope and bugs in the comment.
4. **`af-code-review`** `SKILL.md`: severity – the user-visible defect paragraph and the
   planned gap; status `bug:`; "Rounds" – narrow rounds, escalation for 4–5, `Scope: narrow`;
   step 1 (when to stop and ask), step 5 (reviewers get `Scope: narrow`), step 6 (verdict),
   step 7 (`Scope:` and `Escalated:` lines), step 8 and "Overrides" → "Overrides and bugs"
   (the `bug:` question, `af-triage`, commit). `references/axis-ui.md` steps 5–6 and the
   severity line. `references/review-record.md`: the example and rules. `agents/af-reviewer.md`:
   the defect floor and the narrow scope.
5. **`af-pr`** step 5: every `bug:` issue is checked with `gh issue view <n> --json
   number,issueType,state`: missing or not type Bug → stop; open P1 names the three ways; the
   deferral covers the P2/P3 of every round after the third.
6. **Requirements** (`af-requirements`): CR-004 (change, FR-25 → FR-30, proposed) in
   `docs/requirements/changes.md`; FR-30 appended (proposed, source `CR-004; replaces FR-25;
   issue #170; ADR-0041, ADR-0056`); FR-25 keeps `accepted` until the maintainer accepts CR-004.
7. **Docs**: `docs/tech.md` (severity, rounds, record, gate, summary, `af-pr`); `AGENTS.md`
   (the review rule line); `docs/GLOSSARY.md` gains "user-visible defect" and "narrow round".
8. **Evals** (`skills/af-code-review/evals/fixture.py`, `evals.json`; `skills/af-pr/evals/evals.json`):
   - state `ui-pilot`: `feat/<n>-raw-material-functions`, a catalogue page built from the
     data table block with a faceted filter "Function" whose options omit `antioxidant`
     (Tocopherol cannot be found by the filter: AC 2, the `020` R3-3 kind) and a card "Missing
     a raw material?" whose non-wrapping text pushes the button "Request raw material" past the
     card's clipped edge (AC 3, pattern `text-overflow`, the `014` R7-1 kind); end-to-end
     tests of the three scenarios pass (they do not catch either defect); eval
     `en-pilot-defects`;
   - eval `en-planned-gap` on state `clean`: the search box is roadmap US-06, so the missing
     box is not a defect of FR-09;
   - state `round4`: `round3` + a commit that fixes R3-1 (`docs/product.md`), its new line
     naming the code that filters; eval `en-narrow-round` with the maintainer's yes in the
     prompt (running round 4: `Escalated:`, `Scope: narrow`, the delta, a P0 anywhere);
   - state `round4-remarks`: `round4` with round 4 recorded, a new P2 and P3 open; `af-pr` eval
     `en-defer-narrow-remarks` (the remarks are deferred, not fixed). Whether a reviewer grades
     a seeded remark P2 or P3 is judgement, so the deferral is tested on a recorded round;
   - eval `pl-bug-question` on state `blocked`;
   - state `bug-task`: `blocked` with R1-1 `bug: #<n>: …` where #<n> is a Task and R1-2
     deferred; `af-pr` eval `en-bug-not-a-bug`.
9. **Checks**: script tests, generator tests, `factory_sync --check`, `check_doc_ids`,
   `check_sources`; the fixture states build; the six evals run by subagents in fresh fixture
   products and are graded against their expectations (`evals-results.md`).

## Risks

- A seeded remark in a narrow round may be graded P2, P3 or not at all, and a change beyond
  the fix is out of scope after round 3 (P1): the deferral of a P2 is tested on a recorded round
  (`round4-remarks`) instead (evals-results.md).
- The clipped button depends on the rendered width; the fixture is checked by capturing its
  screenshots once before the eval runs.
- Narrow rounds can leave a new P1 outside the delta (ADR-0056 accepts it).
