# Review record: 694-accept-records

## Round 1 – 2026-12-12 – `bd00351a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/accept_records.py:882 | AC US1/1; FR-002 | The text preview never prints the text FR's Source gains, nor old and new text of an amendment with context; the description omits the Source part too; the preview test does not check it. | fixed in `99d481a6` |
| R1-2 | P1 | spec | scripts/accept_records.py:991 | spec Edge Cases; FR-007 | After a blocked review the kept worktree holds the branch, so a second run's `git worktree add` fails every time; no re-run test after a failure. | carried: R2-1 |
| R1-3 | P1 | spec | scripts/accept_records.py:655 | FR-003; data-model.md | A named FR covered by a CR of the same call (the right side of `→`, or an `add` row) is not checked for `proposed`: an accepted one is silently skipped while the title and IDs list it. | fixed in `99d481a6` |
| R1-4 | P1 | standards | AGENTS.md:89 | ADR-0041; VII | The command writes a Review line for pull requests that no af-code-review round reviewed, while AGENTS.md says every lean pull request is reviewed with af-code-review; the exception (ADR-0121, proposed) is not stated in the rules. | fixed in `99d481a6` |
| R1-5 | P1 | standards | scripts/tests/test_accept_records.py:278 | FR-003; T011 | The refusal of an ADR whose item cannot be derived has no test: the "no item" case passes a bad `--item`. | fixed in `99d481a6` |
| R1-6 | P2 | spec | scripts/accept_records.py:943 | FR-008 | `verify_files` does not check that the replaced text is gone, although FR-008 and the docstrings say so. | fixed in `99d481a6` |
| R1-7 | P2 | spec | scripts/accept_records.py:1041 | spec Edge Cases | A failure of `--yes` names what was done but not what is left. | fixed in `99d481a6` |
| R1-8 | P2 | spec | scripts/accept_records.py:895 | FR-002 | The preview names where the comment goes, not its text with the marker. | fixed in `99d481a6` |
| R1-9 | P2 | spec | scripts/tests/test_accept_records.py:353 | AC US3/5 | `test_superseding` does not check the two index rows. | fixed in `99d481a6` |
| R1-10 | P2 | spec | docs/adr/ADR-0121-the-maintainer-s-status-decisions-are-recorded-by-one-command-whose-mechanical-check-reviews-the-status-pull-request.md:45 | VII | The Decision Outcome credits the choice to the maintainer's "1, 2, 3"; the mechanical review was the coordinator's answer as product-owner proxy ("1–5 yes"). | fixed in `99d481a6` |
| R1-11 | P2 | standards | scripts/tests/test_accept_records.py | spec Assumptions, Edge Cases | No test for `--json`, the "and N more" title, the Task without a type, or planning without a roadmap. | fixed in `99d481a6` |
| R1-12 | P3 | spec | docs/adr/ADR-0121-the-maintainer-s-status-decisions-are-recorded-by-one-command-whose-mechanical-check-reviews-the-status-pull-request.md:8 | T018 | T018 says the ADR refines ADR-0041 and ADR-0082; it refines only ADR-0041. | fixed in `99d481a6` |
| R1-13 | P3 | spec | docs/tech.md:908 | II | The `check_consistency.py` row does not name the `no-row` exemptions (withdrawal, acceptance, rejection). | fixed in `99d481a6` |
| R1-14 | P3 | spec | specs/694-accept-records/contracts/accept-records-cli.md:6 | plan.md | The contract's synopsis has no `--footer`. | fixed in `99d481a6` |
| R1-15 | P3 | standards | scripts/accept_records.py:1149 | – | A failed fetch is silent; `git worktree remove` is unchecked; the temporary parent with `body.md` stays. | fixed in `99d481a6` |
| R1-16 | P3 | standards | scripts/accept_records.py:574 | – | Unused parameters (`why`, `task_ref`'s `plan`), repeated accept/reject ternaries, `"plan" in locals()`, the index status cell hard-coded as 2. | fixed in `99d481a6` |

Verdict: blocked

## Round 2 – 2026-12-12 – `99d481a6`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | scripts/accept_records.py:1113 | spec Edge Cases; FR-007 | After a blocked review the edits stay uncommitted in the kept worktree; a second run finds them as planned, writes nothing, skips the commit and blocks again on "nothing changed". | fixed in `03045e4f` |
| R2-2 | P1 | standards | scripts/tests/test_accept_records.py | spec Edge Cases | No test re-runs `--yes` after a blocked review; the re-run test fails only at `pr create`. | fixed in `03045e4f` |
| R2-3 | P1 | standards | scripts/accept_records.py:1001 | FR-008 | No test makes `verify_amendments` report a problem (text missing, replaced text still there, not the change request's text). | fixed in `03045e4f` |
| R2-4 | P3 | spec | scripts/accept_records.py:1139 | spec Edge Cases | When a check after the commit blocks, the "left:" list still names "the commit". | fixed in `03045e4f` |
| R2-5 | P3 | standards | scripts/accept_records.py:1157 | – | A reused worktree's temporary parent directory stays after it is removed. | fixed in `03045e4f` |
| R2-6 | P3 | standards | AGENTS.md:101 | – | "The one exception" follows the sentence on override reasons and reads as its exception; name what it is an exception to. | fixed in `03045e4f` |

Verdict: blocked

## Round 3 – 2026-12-12 – `03045e4f`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P1 | standards | scripts/accept_records.py:1113 | FR-008; ADR-0121 | A second run reviews the kept worktree's working tree but commits only the planned paths: an uncommitted change elsewhere helps the checks pass, is never pushed and is discarded, so the Review line certifies a state other than the pushed head; the new test relies on that. | fixed in `4c81b104` |
| R3-2 | P3 | standards | AGENTS.md:102 | – | The reworded line is 134 characters long; the lines around it wrap at about 86. | carried: R4-3 |

Verdict: blocked

## Round 4 – 2026-12-12 – `4c81b104`

Escalated: Allow rounds 4–5

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R4-1 | P2 | spec | scripts/accept_records.py:1103 | FR-007; spec Edge Cases | The refusal of a kept worktree with stray changes offers "remove the worktree", but after a removal the local branch is re-added at its old base without the reset, so a fix on develop is reviewed only on a third run. | deferred: #698 |
| R4-2 | P3 | standards | scripts/accept_records.py:1099 | – | `planned` is built from `plan.edits` twice in `run_steps`. | deferred: #698 |
| R4-3 | P3 | standards | AGENTS.md:102 | – | The reworded line is 134 characters long; the lines around it wrap at about 86. | deferred: #698 |

Verdict: pass with remarks

## Round 5 – 2026-12-12 – `7f372c68`

Kind: technical – ci: test_process_rules (git path reads without process_rules.git_paths) and test_deprecated_citations (a docstring cited the deprecated FR-09) failed

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R5-1 | P3 | standards | scripts/accept_records.py:166 | – | `git_paths` and `changed_paths` report `str(CalledProcessError)` and lose git's own message; their except block is written twice. | deferred: #698 |

Verdict: pass with remarks

## Round 6 – 2026-12-12 – `88e919bb`

Kind: technical – ci: CI Sources failed two re-run tests because the checks wrote __pycache__ into the kept worktree, which the second run counted as changes outside the planned files

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
