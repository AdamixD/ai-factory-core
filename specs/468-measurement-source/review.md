# Review record: 468-measurement-source

## Round 1 – 2026-12-10 – `8882d19b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/session_sources/copilot.py:54 | FR-003, FR-006, SC-002 | A Copilot usage event without `cacheReadTokens` or `cacheWriteTokens` reports them as `0` and its `inputTokens` as fresh input, with no gap; the spec wants `null` with a gap. | open |
| R1-2 | P1 | spec | scripts/session_sources/aggregate.py:149 | FR-006 | A tool with only unattributed sessions for the branch is `measured`, and its attributed part shows zeros (Copilot's subagent share too) instead of zero sessions and `null`. | open |
| R1-3 | P1 | spec | scripts/session_sources/copilot.py:147 | FR-003, spec Edge Cases | An event without a readable timestamp is dropped silently, usage included (also `claude_code.py:134`); a wrong timestamp assumption for Copilot would hide every session as `none` with no gap naming the field. | open |
| R1-4 | P2 | spec | scripts/session_sources/aggregate.py:84 | FR-004 | A session with no recorded branch in a worktree checked out on another branch is attributed there and also unattributed on every other branch its time overlaps. | open |
| R1-5 | P2 | standards | scripts/session_sources/copilot.py:108 | spec Edge Cases | An unreadable Copilot record file drops the session with no gap; the Claude Code adapter counts an unreadable file as one skipped line. Neither path is tested. | open |
| R1-6 | P2 | standards | scripts/tests/test_session_sources.py:32 | – | The git test runs with the developer's global and system git configuration (signing, hooks); other tests isolate it through `repo_builder.py`. | open |
| R1-7 | P2 | standards | scripts/session_sources/cli.py:55 | docs/tech.md | No test covers the exit 2 of a git error (detached HEAD) or of an unreadable `--now`. | open |
| R1-8 | P3 | spec | docs/tech.md:1505 | tasks.md T010 | The command's option list in `docs/tech.md` leaves out `--repo`. | open |
| R1-9 | P3 | standards | scripts/session_sources/cli.py:27 | – | `--away-minutes` repeats the 15 of `aggregate.AWAY`. | open |
| R1-10 | P3 | standards | scripts/session_sources/repo.py:46 | – | `fork_time` has no return annotation. | open |
| R1-11 | P3 | standards | scripts/session_sources/aggregate.py:129 | – | `measure_tool` repeats the "records no branch" test of `_labels`. | open |

Verdict: blocked
