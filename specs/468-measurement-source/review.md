# Review record: 468-measurement-source

## Round 1 – 2026-12-10 – `8882d19b`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P0 | spec | scripts/session_sources/copilot.py:54 | FR-003, FR-006, SC-002 | A Copilot usage event without `cacheReadTokens` or `cacheWriteTokens` reports them as `0` and its `inputTokens` as fresh input, with no gap; the spec wants `null` with a gap. | fixed in `b4bb05b3` |
| R1-2 | P1 | spec | scripts/session_sources/aggregate.py:149 | FR-006 | A tool with only unattributed sessions for the branch is `measured`, and its attributed part shows zeros (Copilot's subagent share too) instead of zero sessions and `null`. | fixed in `b4bb05b3` |
| R1-3 | P1 | spec | scripts/session_sources/copilot.py:147 | FR-003, spec Edge Cases | An event without a readable timestamp is dropped silently, usage included (also `claude_code.py:134`); a wrong timestamp assumption for Copilot would hide every session as `none` with no gap naming the field. | carried: R2-1 |
| R1-4 | P2 | spec | scripts/session_sources/aggregate.py:84 | FR-004 | A session with no recorded branch in a worktree checked out on another branch is attributed there and also unattributed on every other branch its time overlaps. | fixed in `b4bb05b3` |
| R1-5 | P2 | standards | scripts/session_sources/copilot.py:108 | spec Edge Cases | An unreadable Copilot record file drops the session with no gap; the Claude Code adapter counts an unreadable file as one skipped line. Neither path is tested. | carried: R2-3 |
| R1-6 | P2 | standards | scripts/tests/test_session_sources.py:32 | – | The git test runs with the developer's global and system git configuration (signing, hooks); other tests isolate it through `repo_builder.py`. | fixed in `b4bb05b3` |
| R1-7 | P2 | standards | scripts/session_sources/cli.py:55 | docs/tech.md | No test covers the exit 2 of a git error (detached HEAD) or of an unreadable `--now`. | fixed in `b4bb05b3` |
| R1-8 | P3 | spec | docs/tech.md:1505 | tasks.md T010 | The command's option list in `docs/tech.md` leaves out `--repo`. | fixed in `b4bb05b3` |
| R1-9 | P3 | standards | scripts/session_sources/cli.py:27 | – | `--away-minutes` repeats the 15 of `aggregate.AWAY`. | fixed in `b4bb05b3` |
| R1-10 | P3 | standards | scripts/session_sources/repo.py:46 | – | `fork_time` has no return annotation. | fixed in `b4bb05b3` |
| R1-11 | P3 | standards | scripts/session_sources/aggregate.py:129 | – | `measure_tool` repeats the "records no branch" test of `_labels`. | fixed in `b4bb05b3` |

Verdict: blocked

## Round 2 – 2026-12-10 – `b4bb05b3`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P1 | spec | scripts/session_sources/claude_code.py:109 | spec Edge Cases, ADR-0095 | A Claude Code session whose repository lines all lack a readable timestamp, or are all unreadable JSON, is still dropped with no gap; only an unopenable file keeps it. | fixed in `c302bdec` |
| R2-2 | P1 | spec | specs/468-measurement-source/spec.md:152 | FR-004, spec Clarifications | FR-004 (and ADR-0095, data-model.md) now keep a session with no recorded branch in a linked worktree of another branch out of the unattributed work, but the attribution clarification still says "otherwise it is unattributed"; the refinement is not recorded as a clarification. | fixed in `c302bdec` |
| R2-3 | P2 | standards | scripts/session_sources/claude_code.py:117 | spec Edge Cases | The Claude Code half of an unreadable record file (`tally.files`, the kept session with no events) has no test. | fixed in `c302bdec` |
| R2-4 | P3 | standards | scripts/session_sources/claude_code.py:138 | – | The parameter `time` of `_event` has no annotation. | fixed in `c302bdec` |
| R2-5 | P3 | standards | scripts/session_sources/aggregate.py:138 | – | `orphans` and `untimed_usage` (claude_code.py:134) are counted by adding booleans. | fixed in `c302bdec` |
| R2-6 | P3 | standards | scripts/session_sources/copilot.py:177 | – | `datetime.min` is a placeholder time that the caller always replaces or discards. | fixed in `c302bdec` |
| R2-7 | P3 | spec | scripts/session_sources/aggregate.py:120 | FR-006 | The `sessions` gap says "no session of this tool found" although unattributed sessions may be reported. | fixed in `c302bdec` |

Verdict: blocked

## Round 3 – 2026-12-10 – `c302bdec`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R3-1 | P3 | standards | scripts/session_sources/claude_code.py:111 | – | The untimed branch assigns `unknown["records"]` and so overwrites the names of unreadable files that `_Tally.note` wrote; the branch below uses `setdefault`. | deferred: #497 |

Verdict: pass with remarks
