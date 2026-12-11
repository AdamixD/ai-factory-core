---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0091
---
# ADR-0100 Only the lead talks to the human, every item runs in a background worker's worktree, and gated steps stay in the lead's session

## Context and Problem Statement
ADR-0091 made workers portable: a worker is an agent source that may delegate, works flat where
nesting is not available, and never depends on a per-agent `model`. It did not say who starts
workers, which work goes to them, how they report, or where the human's approvals are given.

Core has no coordination protocol. In the pilots and in core's parallel tracks
(2026-12-03 to 2026-12-10) one coordinating session started the others by hand and learned:
- an approval typed in one session does not count in another: merges, status changes of ADRs,
  FRs and CRs, review escalations and licence exceptions were refused when relayed, so the
  human had to visit the sub-session anyway;
- question cards inside a sub-session are invisible to the coordinator, and a background agent
  stuck on a permission prompt simply stops;
- the coordinator's context stays small only when it receives short reports, not diffs;
- parallel work collides unless every session owns disjoint files and its IDs come from the
  coordinator (ADR-0069).

The skills that run gated steps (`af-merge`, `af-adr`, `af-requirements`, `af-code-review` for a
round escalation, the release) assume that the human sits in the session that does the work.

The maintainer settled the model in a grilling on 2026-12-10 (L1–L5); the pull request that
records this ADR quotes the answers. Who talks to the human, who does the work, and where do
gated steps run?

## Decision Drivers
- The human works in one place and never visits a worker (ADR-0099).
- An approval counts in the session where the human gave it.
- The lead's context lasts for many items.
- One protocol in both tools, flat first (ADR-0091).
- No collisions between parallel workers.

## Considered Options
1. One lead that talks to the human and holds every gate; every item goes to a background worker
   in its own worktree from specify to an open pull request; a skill `af-orchestrate` for one
   repository with at most three workers.
2. Approvals relayed from the lead to the workers, so that workers merge and change statuses
   themselves.
3. The lead does small items itself and starts workers only for large ones.

## Decision Outcome
Chosen option: "1", because it keeps every approval in the session where the human typed it
and keeps the lead free for decisions.

- **Only the lead talks to the human (L1).** The lead is the session the human writes in.
  Grilling happens there. A worker, and every helper it starts, never asks the human: it returns
  an open question to the lead in its report (context, options, recommendation), and the lead
  answers within the human's delegation or asks the human in its own session and sends the
  answer back.
- **Every item goes to a worker (L2).** By default each roadmap item, Bug or Task runs in a
  background worker in its own worktree and branch, from its first process step (specify, or the
  fix path of a Bug) to an open pull request; the lead starts it with the grounded input of the
  grilling. The lead does not implement.
- **Gates stay with the lead (L3).** A step with a gate runs in the lead's session after the
  human's yes there: the merge (`af-merge`), a status change of an ADR, FR or CR, a review round
  escalation (ADR-0056), a licence exception (ADR-0024, ADR-0075), a release and its tag, and
  repository settings. A worker opens its pull request itself and stops at "pull request ready"
  or at a question; it never relays an approval and never assumes one. The skills that run a
  gated step get one rule: the approval is taken by the session that runs the step, and a worker
  returns the step to the lead. Starting an item with a worker covers pushing its branch and
  opening its pull request, nothing beyond.
- **`af-orchestrate` (L4).** A new skill beside the router coordinates one repository: the
  brief (the item and its issue, the grounded input, the files the worker owns, the stop points,
  the report format), the stop points (pull request ready with green CI; an open question; a
  gated step or a command outside the allowlist; two failed review rounds in a row), a report of
  at most 15 lines (status, pull request, tests, deviations from the brief, open questions,
  context used), and the board of work from the state's work-in-progress section (ADR-0099).
  The worker is the agent source `agents/af-worker.md` under ADR-0091; the Claude target gets an
  allowlist of routine commands, and Copilot's one-time approvals step stays T-66's. The
  coordination rules become the policy `policies/coordination`, loaded by `af-orchestrate`, not
  always on. Coordination across repositories stays outside core.
- **At most three workers (L5).** At most three workers run at once, on disjoint files that the
  lead checks in their briefs before the start; more only when the human asks. The lead
  allocates new IDs for their branches (ADR-0069).
- **Mechanism unchanged.** ADR-0091 holds: flat first, nested delegation as an enhancement; a
  lead that cannot start a background worker runs the item's steps through helpers itself with
  the same brief, stop points and report.

### Consequences
- Good: the human never visits a worker; every gated step runs where its approval was given.
- Good: the lead's context grows by short reports only.
- Good: parallel items cannot collide on files or IDs.
- Bad: even a one-line fix starts a worker and a worktree.
- Bad: the gated skills and `AGENTS.md` change in one step: today they assume the human in the
  same session, and `AGENTS.md` forbids pushes and pull requests without the maintainer's
  explicit approval, which the start of an item now gives.
- Bad: a worker blocked by a permission prompt stops; the allowlist and the setup step decide
  how often.

### Confirmation
- Evals of `af-orchestrate`: a worker stops before the merge and returns its question; a brief
  with overlapping files is refused; a fourth worker waits.
- Review of the gated skills cites the coordination rule that the session running a gated step
  takes its approval.
- The pilot T-77 runs one product item from the lead on `develop` with a worker in a
  worktree and counts the human's switches between sessions (target 0) and the permission stops.

## Pros and Cons of the Options

### 1. One lead with every gate, workers for every item
- Good: approvals always valid; one place for the human; a small lead context.
- Bad: overhead for tiny items; the gated skills and `AGENTS.md` must change.

### 2. Approvals relayed to the workers
- Good: workers finish their items alone.
- Bad: a relayed approval is refused today and cannot be told apart from an assumed one.

### 3. The lead does small items itself
- Good: less overhead for one-line fixes.
- Bad: the lead's context fills with diffs, and "small" is a judgement that drifts.

## More Information
- Refines ADR-0091: who starts the portable workers, which work they take, how they report and
  where the gates run.
- Requirements: FR-59 (CR-022).
- Related: FR-58; ADR-0024, ADR-0056, ADR-0069, ADR-0075, ADR-0099; roadmap E6 (T-66,
  T-69, and US-46, T-76 and T-77 for this decision).
- Source: the maintainer's grilling of 2026-12-10 (decisions L1–L5), quoted in the pull request
  that records this ADR.
