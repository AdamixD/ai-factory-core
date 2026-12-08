# Implementation Plan: Review rules

**Branch**: `feat/345-review-rules` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

## Summary

Three review rules from #203 Part 3, decided at the feature grilling (D1–D4): axis `spec` grades
behaviour outside the spec P1 and plan / tasks drift P3; CI `Review record` refuses a merge with
a resolution after the last reviewed SHA; a technical round (`Kind: technical – <ci|base merge>:
…`) reviews a CI fix or a resolved base merge after a round that did not block, outside the
three-round limit, with at most two technical rounds before an escalation. ADR-0071 records it.

## Technical Context

**Language**: Python 3 standard library (check, summary, tests); Markdown (skills, docs, ADR).
**Dependencies**: `git` 2.38 or later (`git merge-tree --write-tree`); no network.
**Testing**: `python3 -m unittest discover -s scripts/tests` (`test_check_review_record.py`,
`test_review_summary.py`); `af-code-review` evals (two new fixture states).
**Constraints**: records written before this change keep their result (no `Kind:` line means a
review round); `check_review_record.py` and `review_summary.py` are managed files, so products
get the new rules with their next sync (ADR-0064).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec-driven | Pass – this spec, plan and tasks; grilling decisions D1–D4 in the spec |
| II. `docs/` is the living state | Pass – `docs/tech.md`, CR-010 / FR-43, `review-record.md` in this pull request |
| VII. Decisions are recorded | Pass – ADR-0071 `proposed`; the maintainer sets its status |
| VIII. English | Pass; the maintainer's words in `Escalated:` stay verbatim |

## Design decisions

1. **A-8** (`skills/af-code-review/references/axis-spec.md` step 1): split scope creep into
   behaviour outside the spec, its FRs, acceptance scenarios or Clarifications (P1, `I`) and a
   file or task that `plan.md` / `tasks.md` does not name but that serves the spec (P3). The
   severity table of `af-code-review` gets no new row: the axis reference owns it.
2. **Resolved merge** (`check_review_record.py`): `resolved_merges(sha, head, base)` lists every
   merge commit in `sha..head` not on the base whose parents are not exactly two, or for which
   `git merge-tree --write-tree <parent 1> <parent 2>` exits 1 (conflicts) or writes a tree other
   than the commit's tree. Exit codes other than 0 and 1 fail the check with "cannot verify".
   The full path runs it after the last round's SHA; the lean path after the `Review:` SHA. The
   problem names the commit and asks for a round (technical `base merge` on the full path).
   Parents keep their recorded order, so `merge=union` registers re-merge to the same lines.
3. **Round kinds** (`check_review_record.py`): `rounds()` also reads `Kind:`; `KIND` accepts
   `Kind: technical – ci: <text>` and `Kind: technical – base merge: <text>` (en dash or
   hyphen). For each round the check derives `review_count` (review rounds up to it) and
   `technical_count`. A review round needs `Scope: narrow` when `review_count > 3` and
   `Escalated:` when `review_count == 4` or `> 5` (`escalation_needed` takes the count, not the
   heading number). A technical round needs `Scope: narrow`, a previous round that is not
   `blocked` (and so is not round 1), `Escalated:` when `technical_count > 2`, and for
   `base merge` no `commits_after(previous SHA, its SHA)` other than the record. The P2 / P3
   rules of narrow rounds and the last round's open-P2 exception use "narrow", not
   `number > 3`.
4. **Lean path**: only the resolved-merge rule is new; the `Review:` line's round number keeps
   its meaning (clarify D5).
5. **Summary** (`review_summary.py`): the round line shows ` · technical (<kind>)` for a
   technical round, beside the scope.
6. **Skills**: `af-code-review` – when a round is technical, how to review a resolution
   (`git show --remerge-diff <merge>` for the merge commits of the delta), the question before a
   third technical round, and the Kind line in the record steps; `references/review-record.md` –
   the line, its place (after `Escalated:`, before `Scope:`) and the rules; `af-pr` – a resolved
   base merge needs a technical round before the pull request (the `fix/<N>-<slug>` hotfix step
   included, which today says the merge needs no round). `factory sync` regenerates the copies.
7. **ADR-0071** (`proposed`), index row; **CR-010** and **FR-43** (`proposed`, replaces FR-30)
   through `af-requirements`; FR-30 stays `accepted` and its citations stay until the maintainer
   accepts CR-010 (as CR-004 in #170 / #176); `docs/tech.md` review record section.
   `CHANGELOG.md` is written by `scripts/release.py` at release, not by hand.
8. **Router** (`scripts/factory_status.py`): `feature.review.covers_head` is false after a
   resolved merge, the same rule as the gate.
9. **Evals** (`skills/af-code-review/evals/`): state `scope-drift` (clean + an unplanned export
   behaviour + an unplanned helper file) with `en-scope-drift`; state `ci-fix` (clean-reviewed +
   a lint-only commit) with `en-technical-round`. New states sit in the `clean` block of
   `fixture.py`, away from the data-axis code US-29 edits.

## Project Structure

```text
scripts/ci/check_review_record.py        # rules 2–4
scripts/ci/review_summary.py             # rule 5
scripts/factory_status.py                # rule 8 (covers_head)
scripts/tests/test_check_review_record.py
scripts/tests/test_review_summary.py
scripts/tests/test_factory_status.py
skills/af-code-review/SKILL.md, references/axis-spec.md, references/review-record.md, evals/
skills/af-pr/SKILL.md, skills/af-factory/references/status.md, docs/GLOSSARY.md
docs/adr/ADR-0071-*.md, docs/adr/README.md, docs/requirements/requirements.md, docs/tech.md
CHANGELOG.md, .claude/skills/af-* (generated)
```

## Risks

- `git merge-tree` reads `.gitattributes` from the working tree; CI checks out the head, whose
  attributes are the ones the merge used. A merge done with another driver set shows as resolved
  and asks for a round – a false alarm, not a hole.
- Renumbering the escalation rule by review count changes no existing record: none has a
  `Kind:` line, so the counts equal the heading numbers.
