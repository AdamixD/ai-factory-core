# Contract: the brief, the stop points and the report

The interface between the lead (`af-orchestrate`) and a worker (`af-worker`). Fields and files:
[data-model.md](../data-model.md).

## Stop points (the worker stops and reports; GR-CHAT-008)

| # | Stop point | `Status:` |
|---|---|---|
| 1 | its pull request is open and CI is green on its head | `pr-ready` |
| 2 | a question it cannot decide within the brief | `question` |
| 3 | the next step has a gate – a merge; a status change of an ADR, FR or CR; a review round escalation (ADR-0056); a licence exception (ADR-0024, ADR-0075); a release or its tag; a repository setting | `gate` |
| 3 | a command outside the allowlist or refused by the tool | `blocked` |
| 4 | two review rounds in a row whose verdict blocks (open P0 or P1) | `review-failed` |

A worker never asks the human, never relays or assumes an approval, and never runs a gated step;
starting the item covers pushing its branch and opening its pull request, nothing beyond. A brief may
narrow the stop points (for example "stop at review passed, do not push"), never widen them.

## Report (GR-CHAT-009)

At most 15 lines, these labels in this order, nothing before or after:

```text
Status: gate
Pull request: #42 (checks success)
Tests: unit 212 ok; factory sync --check ok
Deviations: none
Questions: Merge #42 into develop? Context: review round 2 passed, CI green on 1a2b3c4.
  Options: merge now through the train; wait for #41 (shares the roadmap).
  Recommendation: merge now – no file overlaps with #41.
Context: 38%
```

`Questions:` is `none` when there is none. Details stay in the repository (the pull request, the
review record, a handoff), never in the report.

## The lead's side

- Starts at most three items; a fourth waits in the queue (no worktree, no worker).
- Refuses a brief whose `Owns` overlaps an in-flight brief, naming the file and the other item.
- Answers `question` within the human's delegation, or asks the human in its own session and resumes
  the worker with the answer; runs a `gate` step itself after the human's yes in its session.
- Follow-up work on a `pr-ready` item (a failing check, a conflict, review comments) resumes the same
  worker when reachable, else starts a new one on the same worktree and brief; it takes a slot again.
- Never implements; a lead that cannot start a background worker runs the item's steps through
  helpers itself with the same brief, stop points and report.
