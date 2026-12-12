# Review record: 694-accept-records

## Round 1 – 2026-12-12 – `bd00351a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/accept_records.py:882 | AC US1/1; FR-002 | The text preview never prints the text FR's Source gains, nor old and new text of an amendment with context; the description omits the Source part too; the preview test does not check it. | open |
| R1-2 | P1 | spec | scripts/accept_records.py:991 | spec Edge Cases; FR-007 | After a blocked review the kept worktree holds the branch, so a second run's `git worktree add` fails every time; no re-run test after a failure. | open |
| R1-3 | P1 | spec | scripts/accept_records.py:655 | FR-003; data-model.md | A named FR covered by a CR of the same call (the right side of `→`, or an `add` row) is not checked for `proposed`: an accepted one is silently skipped while the title and IDs list it. | open |
| R1-4 | P1 | standards | AGENTS.md:89 | ADR-0041; VII | The command writes a Review line for pull requests that no af-code-review round reviewed, while AGENTS.md says every lean pull request is reviewed with af-code-review; the exception (ADR-0121, proposed) is not stated in the rules. | open |
| R1-5 | P1 | standards | scripts/tests/test_accept_records.py:278 | FR-003; T011 | The refusal of an ADR whose item cannot be derived has no test: the "no item" case passes a bad `--item`. | open |
| R1-6 | P2 | spec | scripts/accept_records.py:943 | FR-008 | `verify_files` does not check that the replaced text is gone, although FR-008 and the docstrings say so. | open |
| R1-7 | P2 | spec | scripts/accept_records.py:1041 | spec Edge Cases | A failure of `--yes` names what was done but not what is left. | open |
| R1-8 | P2 | spec | scripts/accept_records.py:895 | FR-002 | The preview names where the comment goes, not its text with the marker. | open |
| R1-9 | P2 | spec | scripts/tests/test_accept_records.py:353 | AC US3/5 | `test_superseding` does not check the two index rows. | open |
| R1-10 | P2 | spec | docs/adr/ADR-0121-the-maintainer-s-status-decisions-are-recorded-by-one-command-whose-mechanical-check-reviews-the-status-pull-request.md:45 | VII | The Decision Outcome credits the choice to the maintainer's "1, 2, 3"; the mechanical review was the coordinator's answer as product-owner proxy ("1–5 yes"). | open |
| R1-11 | P2 | standards | scripts/tests/test_accept_records.py | spec Assumptions, Edge Cases | No test for `--json`, the "and N more" title, the Task without a type, or planning without a roadmap. | open |
| R1-12 | P3 | spec | docs/adr/ADR-0121-the-maintainer-s-status-decisions-are-recorded-by-one-command-whose-mechanical-check-reviews-the-status-pull-request.md:8 | T018 | T018 says the ADR refines ADR-0041 and ADR-0082; it refines only ADR-0041. | open |
| R1-13 | P3 | spec | docs/tech.md:908 | II | The `check_consistency.py` row does not name the `no-row` exemptions (withdrawal, acceptance, rejection). | open |
| R1-14 | P3 | spec | specs/694-accept-records/contracts/accept-records-cli.md:6 | plan.md | The contract's synopsis has no `--footer`. | open |
| R1-15 | P3 | standards | scripts/accept_records.py:1149 | – | A failed fetch is silent; `git worktree remove` is unchecked; the temporary parent with `body.md` stays. | open |
| R1-16 | P3 | standards | scripts/accept_records.py:574 | – | Unused parameters (`why`, `task_ref`'s `plan`), repeated accept/reject ternaries, `"plan" in locals()`, the index status cell hard-coded as 2. | open |

Verdict: blocked
