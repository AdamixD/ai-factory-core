---
domain: coordination
scope: org
applies-to: [skill:af-orchestrate]
version: 0.1.0
---
# Policy: coordination

How the lead and its workers share the work of one repository (core ADR-0100, FR-59). These
rules load with the skill `af-orchestrate` and reach the worker through its brief, not every
session. GR-CRD-001 becomes `MUST` once a deterministic check of it exists (core ADR-0058); the
evals of `af-orchestrate` (a worker stops before the merge and returns its question) are the
review evidence until then.

### GR-CRD-001
**SHOULD** – Only the lead, the agent the human talks to, asks the human: a worker – an agent without a direct channel to the human, a sub-agent or a separate session – stops and returns to the lead when its pull request is ready, when a question is open, when the next step has a gate (a merge; a status change of an ADR, FR or CR; a review round escalation; a licence exception; a release and its tag; a repository settings change) or when the tool refuses an action; the gated step runs in the lead's session, where the human types the approval, a worker never relays an approval or assumes one, and starting an item with a worker covers pushing its branch and opening its pull request, nothing beyond.

```text
# Incorrect
Worker: "The human approved the merge in the lead's session, so I ran scripts/merge-pr.sh 42."
Worker: "Should I use a badge or plain text for the status?" (asked in its own session)
# Correct
Worker report: Status: gate – Pull request #42 is ready with green checks; merge it?
Lead (in its session, after the human's yes): runs af-merge for #42.
```
Rationale: an approval counts in the session where the human gave it, so the gated step runs there and the human never visits a worker.

### GR-CRD-002
**SHOULD** – A worker's report to the lead has at most 15 lines – its status, its pull request or commit, the tests, the deviations from the brief, the open questions each with context, options and a recommendation, and the context used – and the details stay in the repository (the pull request, the review record, a handoff).

```text
# Incorrect
(a 200-line report with the full diff, the review table and the test log)
# Correct
Status: question
Commit: 1a2b3c4 (no pull request yet)
Tests: web unit 41 ok
Deviations: none
Questions: Badge or plain text for the status? Options: badge; text. Recommendation: badge.
Context: 31%
```
Rationale: the lead's context lasts for many items only when it receives short reports, not diffs.
