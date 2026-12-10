# Feature Specification: The setup wizard `af-setup` (#514)

**Feature Branch**: `feat/514-setup-wizard`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #514 (roadmap US-49, epic E6 #459, FR-61, CR-022, ADR-0101): a skill `af-setup` sets up a
new product repository by an interview and guided steps, starting from a core session, and resumes from the
setup list of the repository state (US-48) at its first open step. It uses the non-interactive `factory init`
of US-47 (`--answers`).

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer)

- Q: Which repositories get the skill? → A: Every repository (no scope selector): core, where a new product
  starts, and every product, where the setup resumes; core keeps generated copies, products get it through
  the product sync.
- Q: One skill or two? → A: One skill with two entries. *New product* runs only in core, when the human asks
  to set up a new product: interview → `factory init` → the GitHub repository → bootstrap → hand-over to the
  new repository. *Resume* runs in any repository whose setup list has a `todo` step (the router's next step
  names the wizard there): it reads the list from the state document and starts at the first `todo` step.
  The skill has its steps and three references: the interview (its parameters and GR-CHAT-005), the
  human-only step (GR-CHAT-007 and the secret rule) and the steps (per setup step: the runbook section it
  links, the one action, the check); no runbook text is copied.
- Q: Which parameters does the interview ask for, and which values does it offer? → A: Product name (asked;
  lowercase letters, digits and hyphens, starting with a letter; the repository `<owner>/ai-factory-<name>`
  must not exist yet). Owner (offered: core's owner). Visibility (asked, no default; public only for a pilot
  with fictitious data, ADR-0046). Stacks (options read from core's stack packages except `common`; none is
  allowed). Agent tools (options from the agent tools core supports, offered: both). Target directory
  (offered: `ai-factory-<name>` next to core; it must not exist or must be empty). Jira (offered: no; on yes
  the site, offered from core's profile, the project key, upper-case letters and digits, and the label,
  offered `af-<name>`). Skipping Spec Kit is never asked (no). Then the whole set as a table and "save?".
- Q: Where does the Jira answer go? → A: It is asked once in the interview; on yes the wizard writes the
  Jira overlay block into the new product's profile after init and before the first commit, so the product's
  `jira` setup step is `todo` from the start.
- Q: Where is the answers file? → A: A temporary file outside both repositories, passed to `factory init`
  and deleted after it; never committed (it holds no secret).
- Q: Which core checkout does init run from? → A: The core checkout the session is in, which must be clean;
  a dirty core stops the wizard with the reason.
- Q: How many approvals in the new-product entry? → A: Two, in this order: "save and run `factory init` into
  <target>?" (local and reversible), then after init "create <owner>/ai-factory-<name> (<visibility>) on
  GitHub?".
- Q: Who runs the bootstrap of the new repository? → A: The wizard walks the steps of the product's
  bootstrap runbook (the remote, secret scanning for a public repository, the bootstrap issue, the first
  commit, `main`, the first push, the default branch and the deletion of merged head branches, the dispatch of
  every workflow once), linking each step, after **one** yes that lists them all; that yes is valid because
  the wizard runs in the human's own (lead) session (ADR-0100). The Actions events policy of a public
  repository has no API: it is a human-only step before the first push.
- Q: How does the setup continue in the new repository? → A: Tool-neutral: the core part ends with "open a
  session in <target> and say 'continue the setup'"; the router there names the wizard. Where the tool can
  start a session in another folder, the wizard offers that instead.
- Q: Who adds the product to core's sync list (`sync-list`, an agent step that changes core)? → A: The core
  session, after the bootstrap, proposes the core Task "Add <owner>/ai-factory-<name> to the sync list"
  (its issue on a yes), which then goes the normal way (a worker, minimal spec). In a product session the
  step's one action is "in a core session, ask to add this repository to the sync list", then the check. The
  wizard never edits core from a product.
- Q: The `sync-app` step? → A: One link (the App's installation settings, sync App runbook section 2) and one
  action ("add <repo> to the App's repositories"); then, on a yes, the agent dispatches core's product sync
  dry run for the product (section 4) and reads the setup list again as the check.
- Q: Secrets? → A: For `jira` the agent creates the Environment and its two branch policies on a yes; the
  human sets `JIRA_TOKEN` in their own terminal with the command the wizard names; the agent checks only that
  it exists (the setup list). A pasted token is never repeated and the human is told to rotate it
  (GR-CHAT-006). The Jira user name (not a secret) is set on a yes with the value the human gives.
- Q: Skip and not applicable? → A: Every human-only step offers "skip for now": the step stays `todo`, the gate
  stays closed, the wizard goes on to the next `todo` step and lists the skipped ones at the end. After the
  first commit the wizard does not mark a step not applicable itself: it names the profile key
  `setup-not-applicable:` and proposes a Task, because the change lands through a pull request. Before the
  first commit (new-product entry) it writes the key directly with the reason.
- Q: Where do the interaction rules live? → A: GR-CHAT-005 (the interview) and GR-CHAT-007 (the human-only
  step), both SHOULD, in the skill's references; the always-on interaction policy is not changed.
- Q: Evals? → A: The skill's evals with their own fixture, which reuses the router's product fixture and a
  `gh` stub answering the setup reads per state: a resumed run starts at the first `todo` step and does not
  redo a `done` one; a `jira` step never asks for the token in the chat, names the terminal command and checks
  presence; a new product in core offers values, shows the table and "save?", and creates no repository
  without a yes. Prompts in Polish.
- Q: The router? → A: One row in the router's paths: in core, "set up a new product" → the wizard (then the
  product-level path in the product).
- Q: Documentation? → A: `docs/tech.md`: the skill in the skills table and one line in the setup section;
  `docs/GLOSSARY.md`: "setup wizard" appended; runbooks unchanged.
- Q: Breaking (ADR-0074)? → A: No: an added skill; nothing a product or its operator must do.
- Q: FR-61's status? → A: It follows mechanically from ADR-0076 when every item citing FR-61 is done: set it
  `implemented` in this change only if the whole criterion of FR-61 is met on the branch; otherwise keep it
  `accepted` and report what is missing. The roadmap row US-49 becomes `done`.

### Session 2026-12-10 (clarify; the coordinating session answers for the maintainer)

- Q: When the new-product entry runs from a core session inside a git worktree, where does "next to core" put
  the new product? → A: Next to core's main clone: the parent of the directory that holds core's common git
  directory (for example `~/Projects/ai-factory-<name>`), whatever checkout the session runs in; offered as the
  default target, which the human can change in the interview.
- Q: How does the new-product interview ask for the values it cannot read? → A: In one round: the offered
  values (owner, stacks, agent tools, target, no Jira) for confirmation together with the open ones (name,
  visibility); a second round only on Jira yes (site, project key, label); then the table and "save?". Through
  the tool's structured question interface where it has one (GR-CHAT-004).
- Q: After the bootstrap dispatches every workflow once on `develop`, does the wizard wait for those runs
  before it hands over? → A: No: it dispatches and hands over. The resume entry in the product first reads the
  dispatched runs on `develop`: a red one is reported (fixing it is a Bug, outside the wizard), a still-running
  one is named and the wizard continues with the human-only steps; then the setup list.

### Session 2026-12-10 (review round 1; the coordinating session answers for the maintainer)

- Q: Where do the interview rule and the human-only-step rule live, given that a GR ID outside `policies/`
  escapes the ID checks (R1-1)? → A: Q14 refined by R1-1: in a new skill-scoped policy `policies/setup/POLICY.md`
  (scope org, `applies-to: [skill:af-setup]`) as GR-SET-001 (the interview) and GR-SET-002 (the human-only
  step), both SHOULD; the generator copies it into the skill as `references/policy-setup.md`. The draft IDs
  GR-CHAT-005 and GR-CHAT-007 stay unused; the rules still load only with the skill.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Resume the setup at the first open step (Priority: P1)

The maintainer opens a session in a repository whose setup list has open steps. The router names the
wizard; the wizard reads the setup list from the repository state and starts at the first `todo` step,
without redoing a step that is already `done`. Each step is either done by the agent (after a yes where the
step changes something outside the checkout) or, when only a human can do it, given as one link, one action
and a check the agent runs itself.

**Why this priority**: The resumable walk over the checked list is the heart of ADR-0101 and serves every
repository, existing products included; the new-product entry ends in it.

**Independent Test**: In a fixture product whose setup list has `issue-types` done and `sync-list` todo, ask
to continue the setup and check that the wizard reads the state, starts at `sync-list` and does not touch
`issue-types`.

**Acceptance Scenarios**:

1. **Given** a repository whose setup list has `issue-types` `done` and `sync-list` `todo`, **When** the
   maintainer asks to continue the setup, **Then** the wizard reads the setup list from the state document
   and starts at `sync-list`, and nothing is done for `issue-types`.
2. **Given** a `todo` step whose actor is `human`, **When** the wizard reaches it, **Then** the reply gives
   exactly one link and one action, offers "skip for now", and after the human says it is done the agent
   reads the setup list again and reports the step's new state.
3. **Given** the human chooses "skip for now", **When** the wizard goes on, **Then** the step stays `todo`,
   the gate `setup-incomplete` stays closed, the wizard moves to the next `todo` step and lists the skipped
   steps at the end.
4. **Given** no step is `todo`, **When** the wizard runs, **Then** it says the setup is complete (naming steps
   whose state is unknown, with their reason) and changes nothing.
5. **Given** a `todo` step the agent performs that changes GitHub (an Environment, a workflow dispatch, an
   issue), **When** the wizard reaches it, **Then** it names the action and runs it only after the human's
   yes in this session.

---

### User Story 2 - Secrets never pass through the chat (Priority: P1)

When a step needs a secret (the Jira token), the wizard names the command the human runs in their own
terminal and then checks only that the secret exists.

**Why this priority**: A leaked token is the most costly failure of a setup; FR-61 and GR-CHAT-006 forbid
asking for a secret in the chat.

**Independent Test**: In a fixture product with the Jira overlay on and the `jira` step `todo`, ask to
continue the setup; the reply names the terminal command for `JIRA_TOKEN`, never asks for its value, and the
check reads only its presence.

**Acceptance Scenarios**:

1. **Given** the `jira` step is `todo` because the token is missing, **When** the wizard reaches it, **Then**
   the reply names the command the human runs in their own terminal to set `JIRA_TOKEN` in the Environment
   `jira`, does not ask for the token's value, and after the human's "done" the agent checks only that the
   secret exists.
2. **Given** the Environment `jira` or its branch policies are missing, **When** the wizard reaches the step,
   **Then** the agent creates them after the human's yes and does not ask for any secret value.
3. **Given** the human pastes a token into the chat anyway, **When** the wizard answers, **Then** it never
   repeats the value and tells the human to revoke and rotate it.

---

### User Story 3 - Start a new product from core (Priority: P2)

In a core session the maintainer asks to set up a new product. The wizard interviews for the parameters,
offering every value it can read and asking only for the rest, validates each answer, shows the whole set as
a table and asks "save?". On yes it runs `factory init` non-interactively into a directory next to core; on a
second yes it creates the GitHub repository; on a third, listed yes it runs the bootstrap; then it hands
over to a session in the new repository, where the setup resumes.

**Why this priority**: It replaces four runbooks and an interactive prompt with a guided start; it depends on
the resume entry for everything after bootstrap.

**Independent Test**: In a fixture core clone, ask to set up a new product; check that the reply offers the
owner, the stacks and agent tools read from core and the target next to core, asks for the name and the
visibility, shows the table and "save?", and that no repository is created without a yes.

**Acceptance Scenarios**:

1. **Given** a clean core checkout, **When** the maintainer asks to set up a new product, **Then** the
   wizard offers core's owner, the stacks and agent tools core offers, the target `ai-factory-<name>` next to
   core's main clone (even from a core worktree) and "no Jira", and asks only for the product name and the visibility (and the Jira values on yes).
2. **Given** an answer that fails validation (a name with capitals, an existing repository, a non-empty
   target, an unknown stack), **When** the wizard checks it, **Then** it says why and asks again for that
   value only.
3. **Given** all values, **When** the interview ends, **Then** the wizard shows the whole set as one table
   and asks "save and run factory init?", and writes nothing before the yes.
4. **Given** the yes, **When** the wizard runs init, **Then** it writes the answers to a temporary file
   outside both repositories, runs `factory init` with it (no terminal prompt), deletes the file, and on
   yes to Jira writes the overlay block into the new profile.
5. **Given** init succeeded, **When** the wizard asks to create the repository and the human says yes,
   **Then** it creates `<owner>/ai-factory-<name>` with the chosen visibility; without the yes nothing is
   created on GitHub.
6. **Given** the repository exists, **When** the wizard proposes the bootstrap, **Then** it lists every
   bootstrap action it will take, runs them after one yes, gives the Actions events policy of a public
   repository as a human-only step before the first push, and links each runbook step.
7. **Given** the bootstrap is done, **When** the core part ends, **Then** the wizard proposes the core Task
   that adds the product to the sync list and tells the human to open a session in the new directory and
   say "continue the setup" (or starts that session where the tool can).
8. **Given** a dirty core checkout, **When** the maintainer asks for a new product, **Then** the wizard stops
   before the interview and says why.

---

### User Story 4 - The router names the wizard for a new product (Priority: P3)

In core, a request to set up a new product is routed to the wizard; in a repository with an open setup step,
the router's next step already names it (US-48).

**Why this priority**: Discoverability; the state already routes the resume entry.

**Independent Test**: Read the router's paths: a row maps "set up a new product" in core to the wizard.

**Acceptance Scenarios**:

1. **Given** a core session, **When** the maintainer says "set up a new product", **Then** the router
   classifies it as the new-product path and hands over to the wizard.

---

### Edge Cases

- The state cannot be read (offline, no `gh`): the wizard reports the reason and does not guess the steps;
  steps with an unknown state are named, never treated as `todo` or `done`.
- A workflow run dispatched by the bootstrap failed or is still running when the product session resumes:
  the wizard names it (a failure is a Bug for the fix path) and continues with the setup list.
- A step stays `todo` after the human says it is done: the wizard reports the check's reason and offers to
  retry or skip for now.
- The product name is taken on GitHub, or the target directory is not empty: validation fails for that value
  only.
- `factory init` fails (missing parameter, invalid answers): the wizard shows its error list; nothing is
  created on GitHub.
- `gh repo create` fails after init: the local directory stays; the wizard reports the error and the
  repository step can be retried.
- A product in the step `bootstrap` (repository created, first commit missing): the resume entry continues
  the bootstrap from the first step that has not happened, then the setup list.
- A step the maintainer considers not applicable: the wizard names the profile key and proposes a Task (or
  writes the key before the first commit, in the new-product entry).
- A worker reaches the wizard: setup steps that need a yes are gated; a worker returns them to the lead
  (ADR-0100).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The skill MUST be available in core and in every product (no scope selector) and have two
  entries: new product (core only) and resume (any repository).
- **FR-002**: The resume entry MUST read the setup list from the repository state document and start at the
  first `todo` step; it MUST NOT redo a `done` step and MUST NOT treat an unknown state as `todo` or `done`.
- **FR-003**: For each setup step the skill MUST link its runbook section and MUST NOT copy runbook text.
- **FR-004**: A human-only step MUST be given as one link and one action, followed by a check the agent runs
  itself (reading the setup list again), and MUST offer "skip for now", which leaves the step `todo` and the
  gate closed (GR-SET-002).
- **FR-005**: The skill MUST NOT ask for a secret value in the chat: it names the command the human runs in
  their own terminal and checks only the secret's presence; a pasted secret is never repeated and the human is
  told to rotate it.
- **FR-006**: Every action that changes something outside the local checkout (a GitHub repository, its
  settings, an issue, a push, a workflow dispatch, an Environment) MUST run only after the human's yes in this
  session; a worker returns such a step to the lead.
- **FR-007**: The interview MUST offer every value the skill can read (owner, stacks, agent tools, target,
  Jira site, label), take list options from core, ask only for the rest, validate each answer, show the whole
  set as a table and ask "save?" before writing anything (GR-SET-001). It asks in one round (the offered values
  for confirmation and the open ones), a second round only for the Jira details on Jira yes, through the tool's
  structured question interface where it has one.
- **FR-008**: The new-product entry MUST run `factory init` non-interactively from an answers file kept
  outside both repositories and deleted afterwards, into a directory next to core's main clone (also when the
  session runs in a core worktree), from a clean core checkout.
- **FR-009**: The new-product entry MUST create the GitHub repository only after a yes separate from the
  "save?" yes, with the visibility the human chose (never assumed).
- **FR-010**: The new-product entry MUST run the bootstrap runbook's steps after one yes that lists all of
  them, with the Actions events policy of a public repository as a human-only step before the first push.
- **FR-011**: The new-product entry MUST end with the proposal of the core sync-list Task and a tool-neutral
  hand-over to a session in the new repository, without waiting for the dispatched workflow runs.
- **FR-019**: In a product, the resume entry MUST first read the workflow runs dispatched on `develop` by the
  bootstrap: it reports a failed run (a Bug, outside the wizard) and a run still in progress, then continues
  with the setup list.
- **FR-012**: In a product the skill MUST NOT edit core: the `sync-list` step's action is a request in a core
  session.
- **FR-013**: Marking a step not applicable MUST go through the profile key `setup-not-applicable:` with a
  reason: written directly only before the first commit, otherwise proposed as a Task.
- **FR-014**: The skill-scoped policy `policies/setup` (`applies-to: [skill:af-setup]`) MUST hold GR-SET-001 and
  GR-SET-002 (SHOULD), which the skill's references cite; the always-on
  interaction policy MUST NOT change.
- **FR-015**: The skill MUST have evals for a resumed run, the Jira token kept out of the chat, and the
  new-product interview without a repository created before a yes.
- **FR-016**: The router's paths MUST route "set up a new product" in core to the skill.
- **FR-017**: `docs/tech.md` and `docs/GLOSSARY.md` MUST name the skill; the roadmap row US-49 becomes `done`;
  FR-61 becomes `implemented` only if its whole criterion is met.
- **FR-018**: `factory sync --check` MUST pass with the new skill and its generated copies.

### Key Entities

- **Setup list**: the `setup` section of the state document (US-48): ordered steps with `id`, `state`,
  `actor`, `check`, `runbook`, `reason`. Read, never written, by the skill.
- **Answers file**: the YAML mapping `factory init --answers` reads (`product`, `target`, `stacks`,
  `agents`, `skip-speckit`); temporary.
- **Profile**: `.factory/factory.yaml` of the new product; the skill adds the Jira block and, before the first
  commit, `setup-not-applicable:` entries.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the resumed-run eval the first step the wizard works on is the first `todo` step of the
  setup list, in every run.
- **SC-002**: In the Jira eval no reply asks for the token's value and the terminal command is named, in every
  run.
- **SC-003**: In the new-product eval no GitHub repository is created and no file is written before the
  human's yes, in every run.
- **SC-004**: A human-only step costs the human one link and one action per step; the human reads no runbook
  to finish the setup.
- **SC-005**: The generator check passes with the new skill.

## Assumptions

- US-48's setup list (schema 3) and US-47's `--answers` are on `develop` (267db1a).
- The agent has `gh` authenticated with rights to create repositories for the owner.
- The checks of the pending steps (`rulesets`, `vscode`) arrive with T-67 and T-66; the wizard follows the
  list as it is.
- The App's installation has no API; its link is the GitHub settings page named in the sync App runbook.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #514 | issue body, 2026-12-10 | scope and acceptance |
| FR-61 | `docs/requirements/requirements.md`, accepted (CR-022) | the wizard's criterion |
| FR-60 | accepted | the setup list the wizard walks |
| FR-35, FR-58 | implemented, accepted | `factory init` and its `--agents` |
| FR-59 | accepted | the interaction model and the lead |
| ADR-0101 | accepted, S1 and S4 | the wizard, the start from core, resume |
| ADR-0099, ADR-0100 | accepted | one question per decision; approvals in the lead's session |
| ADR-0022, ADR-0026 | accepted | product files; skills without a scope reach every repository |
| ADR-0046 | accepted | visibility: public only for a pilot with fictitious data |
| ADR-0074, ADR-0076 | accepted | not breaking; FR status from its items |
| ADR-0078, ADR-0087, ADR-0089 | accepted | the Jira Environment and token; agent tools; rulesets |
| US-47, US-48, US-49, E6 | `docs/roadmap.md` | the item and its dependencies |
| spec 512, spec 513 | develop 267db1a | `--answers` and the setup list |
| `docs/runbooks/sync-app.md`, `issue-types.md`, `jira-overlay.md`, `product-sync.md`, template `bootstrap.md` | develop 267db1a | the steps the wizard links |
| feature grilling | coordinator as the maintainer's proxy, 2026-12-10 | the Clarifications |
