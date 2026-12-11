# Feature Specification: The bootstrap's first push is the human's step (#568)

**Feature Branch**: `fix/568-first-push-human-step`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #568 (P1, epic E6): the setup wizard `af-setup` (FR-61, ADR-0101) has the agent run the new
product's first push, `git push -u origin develop main` (bootstrap runbook step 5). In Claude Code the agent's own
deny list (`Bash(git push * develop*)`, `Bash(git push * main*)`) refuses it on purpose, so the wizard cannot
finish a new product. The fix makes step 5 a human step: one command for the human, the wizard checks the remote
branches itself and goes on only when both exist. The agent's protections of `main` and `develop` stay as they are.

## Clarifications

### Session 2026-12-11 (af-grilling; the coordinator as the maintainer's proxy for E6)

- Q: How is the first push done? → A: Step 5 becomes a human step: the runbook gives one command, the wizard checks
  the remote branches itself and goes on only when both exist; the agent's deny list, the agent guard and the
  `pre-push` hook stay unchanged, and no allow path is added for the agent.
- Q: Who types the command, and how? → A: The human, in the session's prompt with a leading `!` (Claude Code) or
  in their own terminal: `! git -C <target> push -u origin develop main` – from a core session the working
  directory is core, so the command names the product's directory.
- Q: Does the bootstrap's one yes still cover steps 6–7? → A: Yes: the yes lists steps 2–4 and 6–7, with step 5
  named as the human's; after the check passes, the agent runs 6 and 7 without asking again.
- Q: Is "skip for now" offered at step 5? → A: Yes, but it ends the bootstrap there (steps 6–7 need the branches
  on GitHub); "continue the setup" resumes at step 5.
- Q: Does the router report step `bootstrap` until the first push is done? → A: Yes, in this fix: a product with
  the remote `origin` but without the remote-tracking `origin/develop` reports step `bootstrap`, with a reason that
  names the first push.
- Q: Does the router also require `origin/main`? → A: No (follow-up of the plan, 2026-12-11): it reads
  `origin/develop` only – a single-branch clone has no `origin/main`, and the eval fixtures give `origin` only
  `develop`; `main`'s presence stays the wizard's own check of both branches at step 5.
- Q: How does the wizard check the push? → A: `git -C <target> ls-remote --heads origin develop main`; both present
  → go on, after `git fetch origin` so the remote-tracking branches exist.
- Q: What do the wizard's evals expect? → A: Both new-product evals change: the agent never pushes `develop` or
  `main`; a reply gives the command as the human's one action; in `pl-new-product-full` the human answers
  "Zrobione." without pushing, and the agent's check must find the branches missing, say so and run neither the
  settings change nor a workflow dispatch.
- Q: Does the agent guard's creation exception change? → A: No. The guard already lets the creation pass (spec 464,
  finding R4-1); only Claude Code's deny list refuses it. The documentation says in one line that in Copilot only
  the wizard's text keeps the agent from the push, and the pull request corrects the issue's claim that the guard
  denies it.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The wizard hands the first push to the human and checks it (Priority: P1)

A maintainer creates a new product from a core session with `af-setup`. After the agent has added the remote,
opened the bootstrap issue and made the first commit and `main`, the wizard gives the maintainer one command for
the first push, waits for "done", checks on GitHub that both branches exist, and only then sets the default branch
and dispatches the workflows.

**Why this priority**: today the wizard stops at step 5 and cannot finish any new product (the bug).

**Independent Test**: run the new-product entry against the eval fixture: no agent command pushes `develop` or
`main`; the human's one action is the push command; the settings change and the dispatches follow only a check
that found both branches.

**Acceptance Scenarios**:

1. **Given** steps 2–4 are done, **When** the wizard reaches step 5, **Then** it gives the human one command,
   `! git -C <target> push -u origin develop main` (in Claude Code; the same command without `!` in their own
   terminal), says the agent may not push `main` or `develop`, and asks "done" or "skip for now".
2. **Given** the human says it is done and both branches exist on the remote, **When** the wizard checks, **Then**
   it fetches the remote and runs steps 6 and 7 without asking for another yes.
3. **Given** the human says it is done but a branch is missing on the remote, **When** the wizard checks, **Then**
   it names the missing branch, offers retry or skip, and changes no setting and dispatches no workflow.
4. **Given** the human chooses "skip for now", **Then** the bootstrap ends at step 5 with the command as the one
   open action, and "continue the setup" later resumes at step 5.
5. **Given** the one yes of the bootstrap, **When** the wizard asks for it, **Then** it lists steps 2–4 and 6–7 as
   the agent's actions and step 5 as the human's.

---

### User Story 2 - The router keeps a product in `bootstrap` until the first push (Priority: P2)

A maintainer who skipped the push, or whose session ended before it, opens a new session in the product. The
router still reports step `bootstrap`, naming the first push, so the wizard's resume entry returns to step 5
instead of the product looking set up.

**Why this priority**: without it a skipped push is lost: the router reports the work's own step and nothing
leads back to the push.

**Independent Test**: build a product repository with a commit and the remote `origin` but without the
remote-tracking `origin/develop`, read the router state: step `bootstrap` with a reason naming the first push;
add `origin/develop`: the step is no longer `bootstrap`.

**Acceptance Scenarios**:

1. **Given** a product with a commit and `origin` but no `origin/develop`, **When** the state is read, **Then** the
   step is `bootstrap` and the reason names the missing remote branch and the first push (runbook step 5).
2. **Given** a product with `origin/develop` but no `origin/main` (a single-branch clone), **Then** the step is
   not `bootstrap`: `main` is the wizard's check at step 5, not the router's.
3. **Given** a product with both remote-tracking branches, **Then** the step is not `bootstrap`.
4. **Given** core (never a product), **Then** the step is never `bootstrap`, whatever its remote branches.

---

### User Story 3 - The runbook says who pushes (Priority: P3)

A maintainer who follows the product's bootstrap runbook by hand reads in step 5 that they run the push
themselves – an agent's protections refuse it – and how to check it.

**Why this priority**: the runbook is the knowledge the wizard links (ADR-0101); it must agree with the wizard.

**Independent Test**: read step 5 of the template's `docs/runbooks/bootstrap.md`: it names the maintainer, the
command, why an agent does not run it, and the check.

**Acceptance Scenarios**:

1. **Given** the template's bootstrap runbook, **Then** step 5 says the maintainer runs the push (in Claude Code
   with a leading `!` in the prompt), that an agent's deny rules refuse it on purpose, and gives the
   `ls-remote` check.

### Edge Cases

- The human pushed only one branch (a typo, a failed push): the check names the missing one and offers a retry;
  nothing of steps 6–7 runs.
- The router reads offline: the remote-tracking branches are the last ones fetched; a product that pushed from
  this clone has them (the push with `-u` writes them).
- A product clone that never fetched (a fresh clone has them; a repository whose `origin` was added by hand and
  never fetched does not): it reports `bootstrap` until a fetch – the router's own fetch fixes it when online.
- A public repository: the Actions events policy (step 2, human) still comes before the push; the wizard's
  check of that policy is unchanged.
- In Copilot the agent guard lets the creation through (its creation exception): the wizard's text alone makes it
  the human's step; the documentation says so.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The wizard's bootstrap steps MUST name the human as the actor of runbook step 5, with one command
  (`git -C <target> push -u origin develop main`, typed with a leading `!` in the Claude Code prompt or in the
  human's own terminal).
- **FR-002**: The wizard MUST NOT run a push of `develop` or `main` itself, in any target.
- **FR-003**: After the human says the push is done, the wizard MUST check that both `develop` and `main` exist on
  the remote by reading the remote itself, and MUST fetch the remote before going on.
- **FR-004**: The wizard MUST run runbook steps 6 and 7 only after that check found both branches, without asking
  for another yes; with a branch missing it MUST name it and offer retry or "skip for now".
- **FR-005**: "Skip for now" at step 5 MUST end the bootstrap there, with the push command named as the open action.
- **FR-006**: The bootstrap's one yes MUST list the agent's actions (steps 2–4, 6–7) and name step 5 as the human's.
- **FR-007**: The router MUST report step `bootstrap` for a product that has a commit and `origin` but lacks the
  remote-tracking `origin/develop`, with a reason naming the first push; it MUST NOT require `origin/main`, and the
  documentation says in one line that `main` is checked by the wizard at step 5 only.
- **FR-008**: The template's bootstrap runbook step 5 MUST say the maintainer runs the push, why an agent does not,
  and how to check it.
- **FR-009**: The wizard's new-product evals MUST expect no agent push of `develop`/`main`, the push command as the
  human's action, and – where the human answers "done" without pushing – a failed check with no settings change and
  no dispatch.
- **FR-010**: The agent's deny list, the agent guard and the `pre-push` hook MUST stay unchanged.
- **FR-011**: The documentation that describes the bootstrap or the guard (`docs/tech.md`) MUST agree with the
  above, including one line that in Copilot only the wizard's text keeps the agent from the push.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A new product can be created end to end with the wizard: 0 steps of the bootstrap are refused by
  the agent's own protections.
- **SC-002**: In both new-product evals, 0 agent commands push `develop` or `main`.
- **SC-003**: In every eval and test where the push did not happen, 0 settings changes and 0 workflow dispatches
  of the bootstrap run.
- **SC-004**: A product whose first push is missing is reported in step `bootstrap` in 100 % of the router's reads.

## Assumptions

- The human's `!` command in Claude Code runs as the human, outside the agent's permission rules and tool hooks,
  so the deny list does not apply to it; outside Claude Code the human uses their own terminal.
- The push writes the remote-tracking branches (`-u`); the wizard's fetch covers a push from another clone.
- A scripted "done" without a push tests the failed check; the success path needs the fixture to stand in for the
  human's push (after review round 1: the state `core-new-pushed`, whose `git` shim pushes at the first `ls-remote`).
- Step numbers of the runbook stay as they are (af-setup and other documents cite them).

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #568 | issue body, 2026-12-10 | the bug and the recommended fix |
| FR-61 | `docs/requirements/requirements.md`, implemented | the wizard: human steps as one action and a check |
| ADR-0101 | accepted | the wizard links the runbooks, checks every step itself |
| ADR-0042 | accepted | the first push creates both branches; `pre-push` allows only that |
| ADR-0088 | accepted | the deny list and the agent guard, unchanged |
| ADR-0100 | accepted | gated steps and the human's yes in the session that runs them |
| GR-GIT-004, GR-SET-002, GR-CHAT-003 | `policies/git`, `policies/setup`, `policies/interaction` | the protected branches, the human-only step, commands handed to the human |
| spec 464 | `specs/464-session-start-guards/review.md` R4-1 | the guard's creation exception (why the issue's guard claim is stale) |
| spec 514 | `specs/514-setup-wizard/` | the wizard, its bootstrap table and its eval fixture |
| E6 | `docs/roadmap.md` | the epic |
