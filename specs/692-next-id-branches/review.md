# Review record: 692-next-id-branches

## Round 1 – 2026-12-12 – `b328c9f7`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/next_id.py:150 | FR-006 | `same_work` groups two places on the same head without checking that the head holds the ID, so two worktrees on one `develop` tip that each wrote CR-010 uncommitted give no clash. | fixed in `ca8386c3` |
| R1-2 | P1 | spec | scripts/next_id.py:323 | FR-003 | The worktree loop does not apply the skips of `develop`, `main` and merged branches that FR-003, the data model and docs/tech.md name. | fixed in `ca8386c3` |
| R1-3 | P1 | standards | scripts/next_id.py:300 | ADR-0056 | Two open pull requests from one head branch overwrite each other in `numbers`, and `next(…)` then raises `StopIteration`: a traceback instead of exit 0. | fixed in `ca8386c3` |
| R1-4 | P1 | standards | scripts/tests/test_next_id.py:230 | ADR-0056 | No test covers the `--no-merged` skip or the skip of a gone branch's worktree. | fixed in `ca8386c3` |
| R1-5 | P2 | standards | scripts/next_id.py:321 | – | The unreadable-worktree path is untested. | fixed in `ca8386c3` |
| R1-6 | P3 | spec | specs/692-next-id-branches/tasks.md:94 | – | T016 (final checks, SC-003 measurement) is open. | fixed in `ca8386c3` |
| R1-7 | P3 | standards | scripts/next_id.py:193 | – | A register that is not UTF-8 in another worktree raises `UnicodeDecodeError`, which the `OSError` guard does not catch. | fixed in `ca8386c3` |
| R1-8 | P3 | standards | scripts/next_id.py:317 | – | The worktree loop's `head` shadows this working tree's `head`. | fixed in `ca8386c3` |

Verdict: blocked

## Round 2 – 2026-12-12 – `fb17f8eb`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | specs/692-next-id-branches/spec.md:80 | AC US2/3 | The acceptance scenarios of User Story 2 read 1, 3, 2. | fixed in `455e4f14` |
| R2-2 | P3 | spec | specs/692-next-id-branches/tasks.md:88 | – | T016 is done, but no committed file records the SC-003 measurement or the quickstart step 3 replay. | fixed in `455e4f14` |
| R2-3 | P3 | standards | scripts/tests/test_next_id.py:267 | – | `test_a_branch_merged_into_the_base_is_skipped` passes without the `--no-merged` filter too; say that it pins the outcome, not the filter. | fixed in `455e4f14` |

Verdict: pass with remarks

## Round 3 – 2026-12-12 – `455e4f14`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|

Verdict: pass

## Round 4 – 2026-12-12 – `39d69dde`

Kind: technical – ci: test_core_citations failed on ADR-0119 cited without the `core ` prefix in the distributed skills

Scope: narrow

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
