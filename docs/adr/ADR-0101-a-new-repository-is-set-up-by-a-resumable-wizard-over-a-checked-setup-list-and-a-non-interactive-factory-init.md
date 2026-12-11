---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0033
---
# ADR-0101 A new repository is set up by a resumable wizard over a checked setup list and a non-interactive `factory init`

## Context and Problem Statement
A new product repository comes from `factory init` (FR-35, ADR-0022), which asks for missing
parameters with `input()` (`generator/factory_init.py`); an agent cannot answer such a prompt.
After init, about eight steps remain, spread over four runbooks: install the sync App and allow
the Actions policy (`docs/runbooks/sync-app.md`), set up the owner's issue types
(`docs/runbooks/issue-types.md`), add the product to the sync list and run the first sync
(`docs/runbooks/product-sync.md`), set up Jira and its secrets (`docs/runbooks/jira-overlay.md`),
and the product's own `docs/runbooks/bootstrap.md` (rulesets, T-67). Some of them only a human
can do (the App installation has no API; secrets never pass through the chat). Nothing lists
them in one place, nothing checks which are done, and new work can start in a repository that is
half set up.

Under ADR-0099 the human answers questions and chooses options; under ADR-0100 the lead runs the
steps. The maintainer settled the setup in a grilling on 2026-12-10 (S1–S4); the pull request
that records this ADR quotes the answers. How is a new repository set up when the human only
answers and chooses?

## Decision Drivers
- The human answers questions and does only the steps that only a human can do.
- Every step is checked from the repository or GitHub, never remembered from the chat.
- One source of truth: the runbooks stay the knowledge for people; nothing is copied.
- Setup survives an interrupted session.
- Secrets stay out of the chat.

## Considered Options
1. A wizard skill `af-setup` over a checked setup list in the state document with a gate, a
   non-interactive `factory init`, and the start from a core session.
2. The runbooks as today, with the router pointing to them.
3. One bootstrap script that does every step in one run.

## Decision Outcome
Chosen option: "1", because it lets the agent do every step it can, checks each step, and
stops only where a human must act.

- **Wizard (S1).** A new skill `af-setup` runs the setup: an interview for the parameters
  (offer every value it can read, ask only for the rest, validate each answer, show the whole set
  and ask before writing it), then each step in order. The router only names it (when the setup
  gate is closed, or when the human asks for a new product). Each step points to its runbook
  section; the wizard copies no runbook text. A step only a human can do is one link, one action
  and a check the agent runs itself; a secret is set by the human in their own terminal and the
  agent checks only that it exists.
- **Setup list and gate (S2).** The state document of `factory_status.py` (ADR-0033) gets a
  section `setup`: per step an `id`, a state (`done`, `todo` or `n/a`), who does it (`agent` or
  `human`) and how it is checked. A closed gate `setup-incomplete` blocks `new-work` while a step
  is `todo`. The wizard is resumable: a new run reads the list and starts at the first `todo`;
  "skip for now" leaves the step `todo` and the gate closed.
- **Non-interactive init (S3).** `factory init` takes every parameter as a flag or from
  `--answers <file>.yaml`. Without a terminal it fails with the list of missing parameters and
  writes nothing; `input()` remains only for a human at a terminal. The flag `--agents` of the
  Copilot target (FR-58) is one of these parameters.
- **Start from core (S4).** A new product starts from a session in core ("set up a new
  product"): after the interview the agent runs `gh repo create` on the human's yes and
  `factory init` into a directory next to core, and the setup continues in a session in the new
  repository, where the wizard resumes from its list.

### Consequences
- Good: the human answers and clicks only where GitHub or a secret requires it.
- Good: a half-set-up repository is visible in the state and cannot start new work by accident.
- Good: the runbooks stay the single source; the wizard and the checks follow them.
- Bad: every setup step needs a check in `factory_status.py`, some through the GitHub API, and
  the list must follow each new runbook step.
- Bad: the gate blocks new work in an existing product until its list is complete or its steps
  are marked `n/a`; existing products need their list filled once after the sync that brings it.
- Bad: one more skill and one more section of the state document to keep in step.

### Confirmation
- Tests of `factory_status.py`: the `setup` section, its states and the gate
  `setup-incomplete`.
- Tests of `factory init`: every parameter by flag and by `--answers`, the error without a
  terminal with the missing parameters and nothing written.
- Evals of `af-setup`: a resumed run starts at the first `todo`; a Jira token is never asked for
  in the chat.
- The CI init smoke runs `factory init` without a terminal.

## Pros and Cons of the Options

### 1. Wizard, checked list with a gate, non-interactive init, start from core
- Good: guided end to end; resumable; checked.
- Bad: the most to build and keep in step.

### 2. Runbooks as today
- Good: nothing to build.
- Bad: the human reads four runbooks; nothing checks the result; an agent cannot answer
  `input()`.

### 3. One bootstrap script
- Good: one command.
- Bad: it cannot do the human-only steps (the App installation, secrets) and cannot resume
  between them; it would duplicate the runbooks.

## More Information
- Refines ADR-0033: the state document holds the setup list and the gate `setup-incomplete`.
- Requirements: FR-60 and FR-61 (CR-022).
- Related: FR-35, FR-58; ADR-0021, ADR-0022, ADR-0042, ADR-0043, ADR-0078, ADR-0089, ADR-0099,
  ADR-0100; roadmap E6 (US-42, T-66, T-67, and US-47, US-48 and US-49 for this decision).
- Source: the maintainer's grilling of 2026-12-10 (decisions S1–S4), quoted in the pull request
  that records this ADR.
