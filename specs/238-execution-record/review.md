# Review record: 238-execution-record

## Round 1 – 2026-12-10 – `ed204e5c`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | standards | scripts/tests/test_execution_record.py:190 | FR-003, spec Edge Cases | No test covers the refusal of an unknown summary version, two tools showing the same step (the earliest wins and names its tool), or the exit 2 of `--away-minutes <= 0` and an unreadable `--now`. | fixed in `bed2facd` |
| R1-2 | P2 | spec | skills/af-factory/references/status.md:30 | ADR-0096, FR-007 | The state reference still says a round covers HEAD when later commits change only `review.md`; a commit that changes only `review.md` and `usage.json` of the spec directory now keeps it too. | fixed in `bed2facd` |
| R1-3 | P2 | spec | specs/238-execution-record/tasks.md:56 | tasks.md T013 | T013 is open and plan.md "Validation" records no results (quickstart, local checks, the local init smoke of T010). | fixed in `eabced66` |
| R1-4 | P3 | spec | skills/af-code-review/SKILL.md:66 | ADR-0096 | The skill defines the commits that keep a round as `review.md` only ("changes more than the record", "a commit that changes only `review.md`"); it does not name `usage.json`. | fixed in `bed2facd` |
| R1-5 | P3 | spec | docs/tech.md:1261 | spec Clarifications | The `af-pr` summary lists the execution record between `check_commits.py` and `check_breaking.py`, as if it ran among the checks; it runs before them. | fixed in `bed2facd` |
| R1-6 | P3 | spec | scripts/tests/test_execution_record.py:199 | AC US1/5 | The refusal test does not cover `main`. | fixed in `bed2facd` |
| R1-7 | P3 | standards | scripts/execution_record.py:280 | – | `problems()` gives one message for an unreadable `at`, a non-string `source` and a mismatch, and accepts a numeric `at` although data-model.md wants a UTC `Z` string. | fixed in `eabced66` |
| R1-8 | P3 | standards | scripts/execution_record.py:230 | – | `(totals or {})` is dead code after the `isinstance` guard, and `segment` repeats the `totals.all` lookup of `tokens`. | fixed in `eabced66` |
| R1-9 | P3 | standards | scripts/tests/test_execution_record.py:173 | – | `self.git("add", "-A")` repeats what `self.commit` does. | fixed in `bed2facd` |

Verdict: blocked

## Round 2 – 2026-12-10 – `eabced66`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | standards | scripts/execution_record.py:111 | – | `branch_commits` calls `process_rules.git_text(..., cwd=root)` directly while the module's `git()` helper does the same; the reason (the path-read lint of `test_process_rules.py` reads the call line) is not named. | fixed in `b19d9ceb` |
| R2-2 | P3 | standards | scripts/tests/test_execution_record.py:227 | – | Two blank lines inside class `Refusals` before `test_bad_options`. | fixed in `b19d9ceb` |
| R2-3 | P3 | standards | scripts/tests/test_execution_record.py:255 | – | `assertNotIn("checklist", found)` cannot fail, since `timeline` iterates `STEPS` only; assert something observable instead. | fixed in `b19d9ceb` |

Verdict: pass with remarks

## Round 3 – 2026-12-10 – `b19d9ceb`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
