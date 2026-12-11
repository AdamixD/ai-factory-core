# Review record: 637-release-npm-cwd

## Round 1 – 2026-12-11 – `1dbb5da4`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | specs/637-release-npm-cwd/spec.md:50 | AC US1/3, FR-002 | AC US1/3 says a failing npm step and a missing `npm` each refuse with the same message and create nothing; the tests cover only a failing `run build`, not a failing `ci` step nor the missing-npm refusal, which `cwd=app` makes a second possible cause of `FileNotFoundError`. | fixed in `bc7903b9` |
| R1-2 | P2 | spec | specs/637-release-npm-cwd/tasks.md:35 | SC-001 | T007, the real build of `origin/main` `5fd8b3ec`, is marked done but its result (the archive's SHA-256) goes only to the hand-over; nothing in the range records the evidence for SC-001. | fixed in `bc7903b9` |
| R1-3 | P3 | spec | specs/637-release-npm-cwd/spec.md:86 | – | The Assumptions name "the CI workflows" among the other `npm --prefix dashboard …` uses, but no workflow uses `--prefix` (research D2); the clarification at spec.md:21 says they "are listed in the plan", but only research.md D2 lists them. | carried: R2-1 |

Verdict: blocked

## Round 2 – 2026-12-11 – `bc7903b9`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R2-1 | P3 | spec | specs/637-release-npm-cwd/spec.md:86 | – | The Assumptions name "the CI workflows" among the other `npm --prefix dashboard …` uses, but no workflow uses `--prefix` (research D2); the clarification at spec.md:21 says they "are listed in the plan", but only research.md D2 lists them. | deferred: #638 |

Verdict: pass with remarks
