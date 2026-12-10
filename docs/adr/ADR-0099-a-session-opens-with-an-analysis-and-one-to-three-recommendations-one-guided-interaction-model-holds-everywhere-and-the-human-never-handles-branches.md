---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0033, ADR-0090
---
# ADR-0099 A session opens with an analysis and one to three recommendations, one guided interaction model holds everywhere, and the human never handles branches

## Context and Problem Statement
A session starts from the always-on rule in `AGENTS.md` and the brief state of
`factory_status.py --brief` (ADR-0090). The router `af-factory` reads the state document and
answers with the stage, the current epic, the branch, the step and one next skill or command
(FR-04, ADR-0033, its step 4). The brief state prints the same facts.

In the pilots and in core's own work (2026-12-03 to 2026-12-10) the maintainer worked in a
different way with the session that coordinated the others: the agent analysed what had changed
(merges, pull requests, CI, open decisions, worktrees left behind), recommended one to three
pieces of work with a reason each, and asked one question with the recommended option first,
where several options could be chosen at once or the maintainer wrote their own. The maintainer never needed
the stage or the epic to choose, and did not know or care which branch the checkout was on.
Today that works only by habit:
- the router's answer is a process report with one next step, not a choice;
- each `af-*` skill ends a step in its own way, and some hand the human a command to type;
- the human's checkout drifts to a work branch, and a stale `develop` misleads the state;
- nothing lists the work in progress across worktrees and branches.

The maintainer settled the interaction model in a grilling on 2026-12-10 (I1–I4); the pull
request that records this ADR quotes the answers. How does a session open, how does every step
talk to the human, and where does the human's checkout stand?

## Decision Drivers
- The human never guesses what to do next, and never has to learn the process to choose.
- One way of talking for every step and both tools (ADR-0008, ADR-0086): text first, the tool's
  question cards where it has them.
- The state comes from the repository and GitHub, never from the chat (ADR-0033).
- The human talks about work items (user stories, pull requests, decisions), not about branches.
- Little always-on context (ADR-0017).

## Considered Options
1. One guided model: the session opens with an analysis of the repository, GitHub and the
   worktrees and one to three recommendations; every step ends with one decision; the lead's
   checkout stays on a fresh `develop` and every item runs in its own worktree.
2. A greeting with the stage, the epic and a menu of two to five options, and an expert mode on
   request that drops the path line and the questions between steps.
3. ADR-0090 unchanged: where things stand and one next step.

## Decision Outcome
Chosen option: "1", because it is the model the maintainer already works in and wants for every
session (I1), and it keeps the process out of the human's way.

- **One interaction model (I1).** The agent analyses, recommends with a reason and asks one
  question per decision, the recommended option first; the human may choose several options at
  once or answer in their own words. There is no expert mode and no other mode.
- **Greeting (I2).** The first reply of a session reads the state and then opens with an
  analysis of the repository, GitHub and the worktrees that shows only what changed or needs
  attention: new merges, work in progress, open pull requests, CI, bugs, pending decisions,
  deferred review findings, worktrees to clean up. It follows with one to three recommendations,
  each with its reason and an alarm always first (the tracker's alarms of FR-57, a red
  `develop`, a P0 or P1 bug), and an "add your own" option; several may be chosen at once. The
  stage and the epic appear only when the human asks or when they block the work. A first
  message that already names concrete work gets one line of state and the work starts; a request
  whose kind differs from the state follows the router's step 2. Which items the analysis shows
  and which recommendations it makes stay the router's to decide (ADR-0033); this ADR fixes the
  shape.
- **Brief state.** `factory_status.py --brief` (ADR-0090) prints the analysis facts above instead
  of the stage and the current epic, which it prints only when a gate on them is closed. The
  always-on rule, `--format claude|copilot`, the start hooks and the entry `/af-factory` of
  ADR-0090 stay.
- **Turn contract (I3).** Every `af-*` skill SHOULD end a finished step with what was done, what
  comes next and why, and one decision. The agent runs commands, scripts and Spec Kit steps
  itself; it hands the human a command only for a step that only the human may do (a secret, a
  setting without an API). Review checks it (ADR-0058); there is no eval for it.
- **No branches for the human (I4).**
  - The lead's checkout stays on a fresh `develop`: `factory_status.py` runs `git fetch` on any
    branch (it moves only the remote-tracking refs, which the work-in-progress section needs)
    and, on a clean `develop`, `git pull --ff-only`; offline (`--offline` or no network) it skips
    both and says so; on a dirty tree or another branch it changes no local branch and no file
    and reports why. This
    refines ADR-0033, whose script never wrote.
  - Every item runs in its own worktree and branch, which its worker creates (ADR-0100).
  - The conversation names items, pull requests and decisions, not branches.
  - The state document gets a section of work in progress computed from the repository and
    GitHub: worktrees, work branches, open pull requests, how far each is behind `develop`, and
    worktrees whose pull request has ended (`scripts/clean_merged.py`). It is also the lead's
    board of work.
- **Rules.** The interaction rules become the always-on policy `policies/interaction`
  (`GR-CHAT-…`): the greeting's shape, the turn contract, one question per decision with the
  recommended option first, secrets kept out of the chat. A `MUST` among them lands only with
  its check (ADR-0058); the rest are `SHOULD`. The coordination rules belong to ADR-0100, the
  interview and human-only steps to ADR-0101.

### Consequences
- Good: the human chooses from concrete, reasoned work and never needs the process vocabulary.
- Good: one model for products, core and both tools; text works where cards do not.
- Good: a fresh `develop` makes the state and the recommendations true at the start.
- Bad: `factory_status.py` now writes to the repository (fetch, fast-forward); FR-22's "without
  writing" changes through CR-022 (FR-60), and the schema of the state document gets a new
  version.
- Bad: the analysis costs GitHub calls at every session start, and recommendations are
  judgement that an agent may get wrong; the evals of the router and review watch it.
- Bad: an experienced human cannot switch the questions off.

### Confirmation
- Tests of `factory_status.py`: fetch and fast-forward on a clean `develop`, nothing on a dirty
  tree or another branch, `--offline`, the work-in-progress section, and `--brief` without the
  stage and the epic unless a gate on them is closed.
- Evals of `af-factory`: a session start (analysis, one to three recommendations with reasons,
  "add your own") and a concrete first request (one line of state, then the work).
- Review of every changed `af-*` skill cites the turn-contract rule of `policies/interaction`.
- The pilot T-77 (after ADR-0100) counts the human's switches between sessions and
  branches (target 0).

## Pros and Cons of the Options

### 1. One guided model, greeting from an analysis, no branches for the human
- Good: the model already proven with the maintainer; one way of talking everywhere.
- Good: work in progress is visible without knowing git.
- Bad: the state script writes and needs the network for its best answer.

### 2. Stage, epic and a menu, with an expert mode
- Good: shows the process position at a glance; experts can go faster.
- Bad: the stage and the epic rarely help to choose; two modes double the rules and the evals.

### 3. ADR-0090 unchanged
- Good: nothing to build.
- Bad: one next step is not a choice; branches and stale `develop` stay the human's problem.

## More Information
- Refines ADR-0033 (the state script fetches and fast-forwards `develop`, and reports work in
  progress) and ADR-0090 (what the first reply and `--brief` show).
- Requirements: CR-022 replaces FR-04 with FR-59 and FR-22 with FR-60.
- Related: FR-57, FR-58; ADR-0017, ADR-0058, ADR-0069, ADR-0100, ADR-0101;
  roadmap E6 (US-44, US-45, US-48, T-77).
- Source: the maintainer's grilling of 2026-12-10 (decisions I1–I4), quoted in the pull request
  that records this ADR.
