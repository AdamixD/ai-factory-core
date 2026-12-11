# Feature Specification: Copilot beside Claude in the product template and docs, and the one-time VS Code step (#466)

**Feature Branch**: `feat/466-template-copilot`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Task #466 (roadmap T-66, epic E6 #459; ADR-0087, ADR-0091): the product template and core's docs
present the Copilot files beside the Claude ones, and a new product's setup includes the human's one-time VS Code
step – the approvals mode and the terminal allowlist in VS Code user settings (which the repository cannot ship,
ADR-0091), and hooks where the organisation allows them (ADR-0105). The template's `AGENTS.md` names the Copilot
files and the entry `/af-factory`; `docs/tech.md`, `docs/structure.md`, `policies/README.md` and the constitution
template follow; the setup list's `vscode` step, reserved by US-48 (#513), gets its check.

## Clarifications

### Session 2026-12-11 (grilling; the coordinator as the maintainer's proxy for E6)

- Q: Where does the VS Code step's text live? → A: One core runbook `docs/runbooks/vscode-copilot.md` (approvals
  mode, the allowlist block to paste, hooks, the check); the setup step `vscode` links its section like every other
  step; the template's `docs/runbooks/bootstrap.md` gets one short step and the template's `AGENTS.md` "Setup (once
  per clone)" one line, both pointing to it.
- Q: Which approvals mode does the runbook set? → A: Keep "Manual permissions" (the default) and rely on the
  allowlist; never "Allow all" or the global auto-approve for this repository, because under `ChatHooks = false`
  the agent guard does not run (ADR-0105).
- Q: What goes into the allowlist? → A: Anchored entries for read-only `git` (status, diff, log, show, ls-files,
  merge-base, rev-parse, fetch, `branch --show-current`, `worktree list`) and local `git add`, `git commit`,
  `git switch`; read-only `gh` (pr view/checks/list/diff, issue view/list, run list/view). Not `git push` and not
  `gh pr create`: each asks the human (an approval card in the main chat, T-64 T6), and one line says this fits
  ADR-0100 (starting an item covers them, and the human still sees the prompt). (The script entries first proposed
  here were withdrawn by the clarification of 2026-12-11 below.)
- Q: Hooks in the runbook? → A: A check-only section: where the organisation allows hooks, trust the folder and
  check that `af-session.json` and `af-guard.json` will run; under `ChatHooks = false` there is nothing to do – the
  always-on rule is the start (ADR-0090); no user hook or folder plugin (ADR-0088, ADR-0105).
- Q: How is the setup step `vscode` checked? → A: From this machine's VS Code user settings (Stable and Insiders,
  the default profile): `done` when the allowlist holds the runbook's marker entry and neither "Allow all" nor the
  global auto-approve is set (the marker was first the entry for `scripts/factory_status.py`; after the
  clarification below it is one of the `git`/`gh` entries the runbook names); no VS Code user settings on this machine → `n/a`;
  otherwise unknown, never `todo`, with the reason and the runbook section – the fact is per human and per machine
  while the gate `setup-incomplete` is per repository. Feature-scoped, no ADR.
- Q: Which targets' files do the template's lists name? → A: Both targets', each tagged with its target (the
  profile's `agents:` selects them), `.github/instructions/af-*` only without the target `claude` (ADR-0103).
- Q: Existing products? → A: No migration: template files are written once (ADR-0022); existing products get the
  setup step's check through the managed `scripts/factory_status.py` and the runbook in core.
- Q: The template smoke? → A: A generator test of `factory init` – a fresh product's `AGENTS.md` names the Copilot
  files and `/af-factory`, its `bootstrap.md` names the VS Code step and core's runbook – plus the react template
  smoke and CI `Init smoke` as acceptance.
- Q: Which VS Code surfaces does the runbook name? → A: Both: the Editor chat (verified by T-64) and the Agents
  window (agent host; not verified – Bug #582: `af-worker` is not offered there as a subagent); the runbook does
  not claim workers work in the Agents window.
- Q: Scope? → A: The v0.4.0 scope is frozen: T-66 stays within its issue scope.
- Q: (coordinator, after implementation, 2026-12-11) Bug #582 was a stale test product – what does the runbook
  say of the Agents window? → A: Exactly: "The Agents window offers the same custom agents as subagents as the Editor chat, `af-worker` included (verified 2026-12-11, VS Code 1.150.0, core #582; `docs/runbooks/copilot-harness-test.md`)." No other Agents-window fact; the #582 session owns
  `docs/runbooks/copilot-harness-test.md`. This replaces the "not verified (#582)" wording of the earlier answer.

### Session 2026-12-11 (clarify; the coordinator as the maintainer's proxy for E6)

- Q: User settings apply to every workspace on the machine, so allowlist entries for `python3 scripts/…`, the
  checks and the Spec Kit scripts would auto-run files of those names in any repository, an untrusted one too – how
  does the runbook handle that? → A: Option B: only the read-only and local `git` and `gh` entries go into the
  allowlist; every `python3` script (`scripts/factory_status.py`, `scripts/execution_record.py`, the checks of
  `AGENTS.md`) and every Spec Kit script asks each time. The runbook lists those commands as "approve when asked",
  with one sentence on why: auto-running repository code by file name is a hole that a warning does not close, and
  with hooks off the manual prompt is the only guard. A dedicated VS Code profile (option C) is a possible later
  improvement, not built now.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A Copilot user sets up VS Code once from one runbook (Priority: P1)

A human who works in a repository with the `copilot` agent (core or a product) opens core's VS Code runbook once
per machine. It tells them which VS Code surface it covers, which approvals mode to keep, the block of allowlist
entries to paste into their **user** settings (not the repository's `.vscode/settings.json`), what stays a manual
approval and why, what to check about hooks under their organisation's policy, and how to confirm the step is
done. After it, an agent's read-only and local `git` and `gh` commands run without a prompt, while every
repository script (the state, the checks, Spec Kit's scripts), a push and a pull request still ask them.

**Why this priority**: without it even the read-only `git` and `gh` commands of a Copilot session can wait for a
click, a background worker's unapproved command waits in the main chat (T-64 T6), and nobody says which prompts
are expected and why; ADR-0091 assigns this step to T-66.

**Independent Test**: read the runbook against the VS Code documentation of 2026-12-11 and the T-64 record: every
setting it names exists with the value shape it shows, the block parses as the user settings expect, every
read-only or local `git` and `gh` command of the routine list matches an entry, and no `git push`, `gh pr create`,
`python3 …` or Spec Kit script does.

**Acceptance Scenarios**:

1. **Given** a human with VS Code and the Copilot harness, **When** they follow the runbook, **Then** they know the
   approvals mode to keep ("Manual permissions"), the settings never to turn on for this repository ("Allow all",
   the global auto-approve) and why, and have pasted one block of allowlist entries into their user settings.
2. **Given** the pasted block, **When** an agent runs `git status`, `git commit …` or `gh pr view …`, **Then** the
   command matches an entry; **When** it runs `git push …`, `gh pr create …`, `python3 scripts/factory_status.py`
   or a Spec Kit script, **Then** no entry matches and the human is asked – the runbook lists these as "approve
   when asked" and says why.
3. **Given** an organisation with `ChatHooks = false`, **When** the human reads the hooks section, **Then** they
   learn there is nothing to set up (the always-on rule is the start) and how to see the policy; **given** hooks
   allowed, **Then** they learn to trust the folder and check that the two repository hook files will run.
4. **Given** the human uses the Agents window, **When** they read the runbook, **Then** it says that the window
   offers the same custom agents as subagents as the Editor chat, `af-worker` included (verified 2026-12-11, #582),
   and claims no other fact about that window.

---

### User Story 2 - The setup list reports the VS Code step from this machine (Priority: P1)

The setup list (spec 513) has kept `vscode` `n/a` "checked once T-66 lands". With T-66, the state reader looks at
this machine's VS Code user settings when the profile's agents include `copilot`: the step is `done` when the
runbook's block is there and no blanket approval is on, `n/a` when VS Code has no user settings on this machine,
and unknown otherwise – with a reason that names what is missing and the runbook section – so af-setup can offer
the one action without blocking new work for everyone.

**Why this priority**: it is how af-setup and the router learn about the step; spec 513 reserved it for T-66.

**Independent Test**: the state reader on a scratch home directory: no settings file → `n/a`; a file with the
block → `done`; a file without it, with "Allow all", with the global auto-approve, or unparseable → unknown with
the matching reason; the gate `setup-incomplete` never closes because of `vscode`.

**Acceptance Scenarios**:

1. **Given** the profile's agents lack `copilot`, **When** the state is read, **Then** `vscode` is `n/a` as today.
2. **Given** `copilot` and no VS Code user settings file on this machine, **Then** `vscode` is `n/a` with a reason
   saying VS Code has no user settings here.
3. **Given** `copilot` and a user settings file whose allowlist holds the runbook's marker entry (one entry of
   the block, named by the runbook) set to approve, with no blanket approval, **Then** `vscode` is `done`.
4. **Given** `copilot` and a settings file without that entry, or with "Allow all" as the default approvals, or
   with the global auto-approve on, or that cannot be parsed, **Then** `vscode` is unknown, its reason names the
   cause, the runbook field points at the runbook's section, and the gate `setup-incomplete` stays open.
5. **Given** the maintainer marked `vscode` not applicable in the profile, **Then** the marking wins, as for every
   step.

---

### User Story 3 - A fresh product describes both tools (Priority: P2)

A product made by `factory init` shows both agent tools from its first commit: its `AGENTS.md` names the
generated Copilot files beside the Claude ones (each tagged with its target) among the files never edited by
hand, names the entry `/af-factory` for a session in either tool, and its "Setup (once per clone)" points to the
VS Code step; its `docs/tech.md` and `docs/structure.md` list the Copilot files; its constitution (from the
preset's template) lists them among the core-managed files; its `docs/runbooks/bootstrap.md` has a short VS Code
step pointing to core's runbook.

**Why this priority**: the template is written once; a product made without these lines never gets them (Q7).

**Independent Test**: run `factory init` into a scratch directory and read the files: each names the Copilot files
and the VS Code step; the react template smoke passes, and CI `Init smoke` passes with one more assertion: the
runner's `vscode` is `n/a` with the reason "no VS Code user settings on this machine" (review R1-5).

**Acceptance Scenarios**:

1. **Given** a fresh product, **When** its `AGENTS.md` is read, **Then** it names `.github/skills/af-*`,
   `.github/agents/af-*`, `.github/hooks/af-*`, `.github/instructions/af-*` (only without the target `claude`) and
   `.github/skills/speckit-*` as generated or installed files never edited by hand, and names `/af-factory`.
2. **Given** a fresh product, **When** its `docs/runbooks/bootstrap.md` is read, **Then** a step names the VS Code
   setup for a human working with Copilot and points to core's `docs/runbooks/vscode-copilot.md`, after the human's
   first push of Bug #568, without renumbering the steps af-setup cites.
3. **Given** a fresh product, **When** its constitution is read, **Then** principle VII names the generated Copilot
   files beside the Claude ones.

---

### User Story 4 - Core's docs name the Copilot files beside the Claude ones (Priority: P3)

A reader of core's `policies/README.md` learns where a rule reaches a Copilot session today (the Claude rules,
read by the Copilot harness, or `.github/instructions/af-*` without the Claude target – ADR-0103) instead of
"planned"; core's `docs/structure.md` and `docs/tech.md` list the new runbook and describe the `vscode` check and
the Copilot approvals instead of "T-66".

**Why this priority**: documentation in the same pull request as the change (constitution); smaller reach than
the template.

**Independent Test**: read the three files: no "planned (E6" for Copilot, no "T-66" placeholder for the approvals
or the `vscode` check; the runbook is listed.

**Acceptance Scenarios**:

1. **Given** `policies/README.md`, **When** "Where a rule reaches" is read, **Then** the GitHub Copilot row names
   what it gets and from where, citing ADR-0103.
2. **Given** `docs/tech.md`, **When** the setup list and the `.claude/settings.json` rows are read, **Then** they
   describe the `vscode` check and point to the runbook for Copilot's approvals.

### Edge Cases

- The human keeps their settings in a non-default VS Code profile: the check reads only the default profile's
  user settings and reports unknown; the runbook says to put the block in the default profile (or accept the
  unknown).
- Only VS Code Insiders is installed: its user settings are read the same way; with both, either holding the block
  is enough.
- The settings file has comments or trailing commas (VS Code accepts them): the check still parses it.
- The allowlist entry is set to `false`, or the allowlist is not an object: not `done`.
- VS Code runs remotely (Remote-SSH, a container): the session's machine has no client user settings; the check
  says `n/a` for this machine – the runbook notes that user settings live on the machine running VS Code's UI.
- The organisation's policy removes "Allow all" or pins the approvals: the runbook's mode still holds; the check
  reads only the user settings file, not the policy.
- CI or a machine without a home directory: `n/a`, never an error.
- Several humans on one repository: each machine reports its own state; the repository-wide gate does not depend
  on it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core MUST hold one runbook `docs/runbooks/vscode-copilot.md` with sections for the surfaces it covers
  (Editor chat verified by T-64; the Agents window offers the same custom agents, `af-worker` included – #582 –
  and no other claim about it), the approvals
  mode, the allowlist block for **user** settings, the commands that stay manual approvals (with the ADR-0100
  line), the hooks check, and the check of the step.
- **FR-002**: The allowlist block MUST match every read-only or local `git` and `gh` command named in the
  clarifications and MUST NOT match `git push`, `gh pr create`, any `python3`/`python` command or any Spec Kit
  script; the runbook MUST list the repository scripts and the push and pull request commands as "approve when
  asked", with one sentence on why for each group (ADR-0100; auto-running repository code by file name in every
  workspace).
- **FR-003**: The runbook MUST say never to turn on "Allow all" or the global auto-approve for this repository, and
  why (ADR-0105: no agent guard under `ChatHooks = false`).
- **FR-004**: The setup step `vscode` MUST be decided from this machine's VS Code user settings (Stable and
  Insiders, default profile) when the profile's agents include `copilot`: `done` (the runbook's marker entry set to
  approve, the allowlist not turned off, no blanket approval), `n/a` (no user settings file) or unknown with the cause; it MUST never be `todo` and MUST never close the gate `setup-incomplete`.
- **FR-005**: The check MUST read settings files with comments and trailing commas, MUST NOT fail the state
  document on an unreadable or malformed file, and MUST use the standard library only (FR-60).
- **FR-006**: The `vscode` step's runbook field MUST point to the allowlist section of the new runbook (the one
  action; the check's section follows it); its id,
  actor (`human`) and place in the list MUST stay (spec 513 FR-008).
- **FR-007**: The pending-item note for `vscode` ("checked once T-66 lands") MUST go from the state reader, the
  af-setup step row and gotcha, and the af-factory status reference.
- **FR-008**: The template's `AGENTS.md` MUST name the generated Copilot files and `.github/skills/speckit-*`
  beside the Claude ones, each tagged with its target, MUST name the entry `/af-factory` for both tools, and its
  "Setup (once per clone)" MUST point to the VS Code step.
- **FR-009**: The template's `docs/runbooks/bootstrap.md` MUST hold a short VS Code step pointing to core's runbook,
  after the human's first push, without renumbering steps 1–8.
- **FR-010**: The template's `docs/tech.md` and `docs/structure.md`, and the constitution template's principle VII,
  MUST name the generated Copilot files beside the Claude ones.
- **FR-011**: Core's `policies/README.md` MUST state where a rule reaches a Copilot session (ADR-0103) instead of
  "planned"; core's `docs/structure.md` MUST list the new runbook and `docs/tech.md` MUST describe the `vscode`
  check and point to the runbook for Copilot's approvals.
- **FR-012**: A generator test MUST assert that a fresh product's `AGENTS.md` names the Copilot files and
  `/af-factory` and its `bootstrap.md` names the VS Code step and core's runbook.
- **FR-013**: Tests MUST cover every state and reason of the `vscode` check (FR-004, FR-005) on a scratch home
  directory, and no test of the state reader may read the real user's VS Code settings.

### Key Entities

- **Setup step `vscode`**: id, actor `human`, check text, runbook section, state (`done`, `n/a`, unknown) and
  reason (spec 513 data model; state `todo` never occurs for this step).
- **VS Code user settings**: per machine and per VS Code edition, the default profile's `settings.json`; the
  fields read are the terminal allowlist and its on/off switch, the default approvals of new sessions and the
  global auto-approve.
- **Allowlist block**: the runbook's entries (read-only and local `git` and `gh` only); one of them, named in the
  runbook, is the marker the check looks for.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a Copilot session set up by the runbook, every read-only or local `git` and `gh` command of the
  routine list runs without an approval prompt, and 100% of pushes, pull request creations, repository scripts and
  Spec Kit scripts still ask the human (checked against the block's entries, and in the pilot T-69).
- **SC-002**: On a scratch home, the `vscode` step reaches each of its states (`n/a`, `done`, unknown with each
  cause) and the gate `setup-incomplete` closes in none of them.
- **SC-003**: A product freshly made by `factory init` names the Copilot files in 4 of 4 places (`AGENTS.md`,
  `docs/tech.md`, `docs/structure.md`, the constitution) and the VS Code step in 2 of 2 (`AGENTS.md`,
  `bootstrap.md`); the react template smoke and CI `Init smoke` pass.
- **SC-004**: No document of core or the template still calls the Copilot rules "planned" or the VS Code step
  "until T-66".

## Assumptions

- VS Code's settings as documented on 2026-12-11: the terminal allowlist `chat.tools.terminal.autoApprove`
  (user settings for Copilot sessions), the default configuration of new sessions `chat.defaultConfiguration`,
  the global auto-approve `chat.tools.global.autoApprove`; the user settings paths per OS. A later VS Code change
  is a fix to the runbook and the check.
- The human runs the agent session on the machine where VS Code's UI runs; remote setups read `n/a` (edge cases).
- The af-setup wizard needs no new logic: it names unknown steps with their reason (spec 514); only its `vscode`
  row and gotcha line change, and its eval fixture (`skills/af-setup/evals/fixture.py`) gives its state read a
  scratch home (review R1-3, FR-013); the rest of `skills/af-setup/` is out of scope.
- The dashboard's code is out of scope; its fixture `dashboard/src/test/dashboard.fixture.json` is generated from the
  state reader, so it is regenerated (the `vscode` entry only), and its generating test gets a scratch home too.
- Existing products keep their hand-written `AGENTS.md` (Q7); they get the check through product sync.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #466 | issue body, 2026-12-10 | scope and acceptance |
| T-66, E6 | `docs/roadmap.md` | the item |
| FR-58 | `docs/requirements/requirements.md` (accepted) | Copilot parity; steps completable without repository hooks |
| FR-60 | `docs/requirements/requirements.md` (accepted) | the setup list in the state document, standard library only |
| FR-61 | `docs/requirements/requirements.md` (implemented) | the wizard; a human step is one link, one action and a check |
| ADR-0022 | accepted | template files are written once by `factory init` |
| ADR-0086, ADR-0087 | accepted | the Copilot harness and the generated Copilot files |
| ADR-0088 | accepted | no user hook or folder plugin; the guarantee without hooks |
| ADR-0090 | accepted | the always-on start rule; hooks only an enhancement |
| ADR-0091 | accepted | the approvals step in user settings belongs to T-66 |
| ADR-0100 | accepted | starting an item approves its push and pull request |
| ADR-0101 | accepted | the setup list, its gate and the wizard |
| ADR-0103 | accepted | `.github/instructions/af-*` only without the Claude target |
| ADR-0104 | accepted | the same-command `SPECKIT_PYTHON_EXECUTABLE` prefix |
| ADR-0105 | accepted | under `ChatHooks = false` no repository or user hook runs |
| US-48, spec 513 | `specs/513-setup-list/spec.md` FR-008 | the `vscode` id, actor and `PENDING` entry |
| T-67, spec 467 | `specs/467-rulesets/spec.md` | the precedent of filling a pending step |
| #568 | merged 2026-12-11 (316117c2) | the template's bootstrap step 5 is the human's push |
| #582 | resolved 2026-12-11 (a stale test product) | the Agents window offers the same custom agents as the Editor chat |
| T-64 | `docs/runbooks/copilot-harness-test.md` (2026-12-10) | the harness facts (T1, T2, T6, T7) and the policy |
| VS Code docs | https://code.visualstudio.com/docs/agents/run/approvals, /docs/agents/reference/ai-settings, /docs/agent-customization/hooks, /docs/configure/settings (read 2026-12-11) | the settings, their shapes and scope, the hook sources, the settings paths |
