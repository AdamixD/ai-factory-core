# Feature Specification: Session start and agent guards in both targets (#464)

**Feature Branch**: `feat/464-session-start-guards`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User Story #464 (roadmap US-44, epic E6 #459; FR-58 → FR-63 through CR-024, FR-59, FR-60; ADR-0088,
ADR-0090, ADR-0099, ADR-0103, ADR-0104, ADR-0105): a session starts the same way in Claude Code and in the VS Code
Copilot harness, with or without hooks – the first answer reads the state and opens with an analysis and one to
three recommendations. The agent guards come from one deny list for both tools on top of `pre-push`, CI and the
merge train. The item also lands two results of the harness test T-64: no `.github/instructions/af-*` beside a
Claude target, and the same-command `SPECKIT_PYTHON_EXECUTABLE` rule for agents. Under the maintainer's policy
`ChatHooks = false` no repository hook runs in Copilot, so the hooks are an enhancement and the always-on rule
is the floor.

## Clarifications

### Session 2026-12-10 (feature grilling with the coordinating session, which answers for the maintainer)

- Q: FR-58 says the Copilot target always writes `.github/instructions`, which ADR-0103 contradicts – how is
  that resolved? → A: A change request CR-024 (type change) adds FR-63, which replaces FR-58: the instructions
  only when `claude` is not among the agents. Both are `proposed`; FR-58 stays `accepted` until the maintainer
  accepts CR-024, which also sets FR-58 to `deprecated (→ FR-63)`.
- Q: Does the start hook bring `develop` up to date and read GitHub? → A: No. It reads the state offline, only
  at the start of a new session (not on resume, clear or compaction where the tool tells them apart); the
  first answer still runs the router online, which syncs `develop` and reads GitHub.
- Q: How do the hooks start Python? → A: Claude Code runs `python3`; the Copilot hook file gives `python3` for a
  POSIX shell and `python` for PowerShell. A hook that cannot start changes nothing (the floor applies).
- Q: How does the state script serve a hook? → A: A tool format option implies the brief state, wraps it in
  the tool's start-hook output, and never fails a hook: on any error it prints valid hook output with one line
  saying the state could not be read, and exits successfully.
- Q: Where is the deny list, and what does it hold? → A: One data file beside the guard script, holding exactly
  the set of ADR-0088 as structured rules. Claude Code's `permissions.deny` stays as a second layer, and a test
  checks that it covers every rule. The extra glob rules of US-46 (tags, `--all`, `--mirror`, quoted arguments
  and others, which only bound the push allow rule) stay only in `permissions.deny`.
- Q: How does the guard read a command? → A: It splits a compound command on `&&`, `||`, `;`, `|` and line
  breaks and checks every simple command, also after `cd …`, `env X=…` and `git -C <dir>`; it resolves a bare
  `git push` or `HEAD` against the current branch and its upstream; a command it cannot parse is allowed
  (the guard is a best-effort layer and never blocks routine work).
- Q: Where are the Claude hooks wired? → A: In the managed `.claude/settings.json` (core and products), since
  the Claude target generates no settings. The Copilot target writes `.github/hooks/af-session.json` and
  `.github/hooks/af-guard.json`, in core too.
- Q: How does the router know "menu"? → A: One line in `af-factory` treats "menu" as a plain "what next", with
  one router eval case; both `AGENTS.md` files name `/af-factory` and "menu".
- Q: Is the change breaking? → A: Yes (`feat!`): a product with both agents loses `.github/instructions/af-*` at
  its next product sync and does nothing by hand (Copilot reads `.claude/rules`); the hooks need nothing.

### Session 2026-12-10 (clarify; the coordinating session answers for the maintainer)

- Q: Does the guard deny `--no-verify` only on `git push`? → A: Yes, on a push only: the rule follows the git
  hooks that exist, and `pre-push` is the only one. When core or a stack adds a commit-time hook (`pre-commit`,
  `commit-msg`), the same change adds `--no-verify` on `git commit` to the deny list; a test asserts that every
  git hook in `scripts/hooks/` has its command denied with `--no-verify`.
- Q: Which forms count as overriding `core.hooksPath`? → A: `git -c core.hooksPath=…` and
  `git --config-env=core.hooksPath=…` on any git command, and `git config … core.hooksPath` with any value other
  than `scripts/hooks` or with `--unset`; setting it to `scripts/hooks` (the setup step) is allowed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A session opens with the analysis in either tool, without hooks (Priority: P1)

A maintainer opens a new chat in Claude Code or in the VS Code Copilot harness in core or in a product. Without
any hook running, the agent's first answer reads the repository state and opens with what changed or needs
attention and one to three recommendations. When the maintainer wanders off the guided path, typing "menu" or
`/af-factory` brings it back.

**Why this priority**: Hooks do not run in the maintainer's Copilot organisation (ADR-0105); the always-on rule
is the only start that works there, and it is the floor in Claude Code too.

**Independent Test**: Read both `AGENTS.md` files and the router: the start rule names the router, the
analysis-first opening, `/af-factory` and "menu"; the router's eval for "menu" expects the same answer as for
"what next".

**Acceptance Scenarios**:

1. **Given** a repository with no hook running, **When** a new session starts, **Then** the always-on rule tells
   the agent to run the router and open with the analysis and one to three recommendations.
2. **Given** a session in progress, **When** the human types "menu", **Then** the router answers as for "what
   next".
3. **Given** a product made by `factory init`, **When** its `AGENTS.md` is read, **Then** it carries the same
   start rule as core's.

---

### User Story 2 - Where hooks run, the start hook puts the brief state into the session (Priority: P2)

Where the tool runs repository hooks (Claude Code; Copilot in an organisation that allows them), a new session
gets the brief state in its context before the first answer, without a tool call and without touching the
network.

**Why this priority**: An enhancement over the floor: faster and harder for an agent to ignore, but not needed
for the start to work.

**Independent Test**: Run the state script with each tool format in a repository and outside one; each output is
the tool's valid start-hook shape carrying the brief text or a "could not be read" line, and the exit is
successful.

**Acceptance Scenarios**:

1. **Given** Claude Code, **When** a new session starts, **Then** its start hook runs the state script offline
   in the Claude format and the brief state reaches the context.
2. **Given** the Copilot target, **When** `factory sync` runs, **Then** it writes a start hook file that runs the
   same script offline in the Copilot format, with a POSIX-shell and a PowerShell command.
3. **Given** a directory that is not a repository with a profile, **When** the script runs with a tool format,
   **Then** it prints valid hook output saying the state could not be read and exits successfully.
4. **Given** a resumed, cleared or compacted Claude session, **When** it continues, **Then** the start hook does
   not run again.

---

### User Story 3 - One deny list guards both tools (Priority: P1)

An agent in either tool tries a command that could bypass the merge train: a push to `develop` or `main`, a
deletion of them, a force push, a push with `--no-verify`, a push that overrides `core.hooksPath`, or
`gh pr merge`. Where the tool runs hooks, the guard refuses it with a reason naming the rule; routine commands
(a push of a work branch, `gh pr create`, read-only git) pass.

**Why this priority**: Protecting `main` and `develop` the same way in both tools is part of FR-58 and NFR-03;
the guard is the agent-side layer and closes the gap the prefix rules leave (a bare `git push` on `develop`).

**Independent Test**: Feed the guard each denied form and a set of routine commands, in the Claude, the Copilot
and the compatible input shapes; denied forms get a deny in the matching output shape, routine ones get no
decision.

**Acceptance Scenarios**:

1. **Given** the checkout is on `develop`, **When** an agent runs a bare `git push`, **Then** the guard denies it.
2. **Given** a compound command `cd x && git push --force origin feat/1-a`, **When** the guard checks it,
   **Then** it denies it.
3. **Given** `git push -u origin feat/464-session-start-guards`, **When** the guard checks it, **Then** it
   allows it.
4. **Given** a command the guard cannot parse, **When** it checks it, **Then** it allows it and exits
   successfully.
5. **Given** the deny list, **When** the settings test runs, **Then** `permissions.deny` in
   `.claude/settings.json` covers every rule of the list.
6. **Given** the Copilot target, **When** `factory sync` runs, **Then** it writes a tool hook file that runs the
   guard before every tool call.

---

### User Story 4 - A Copilot session sees every rule once (Priority: P2)

In a repository whose profile lists both agents, a Copilot session gets the AI Factory rules once, from
`.claude/rules`, instead of twice. A repository with only the Copilot agent still gets `.github/instructions`.

**Why this priority**: Context budget and no conflicting copies (ADR-0103); it is the breaking part of the
change for products.

**Independent Test**: Run `factory sync` for a profile with both agents and for one with only `copilot`; compare
the written files and the orphans removed.

**Acceptance Scenarios**:

1. **Given** `agents: [claude, copilot]`, **When** `factory sync` runs, **Then** no `.github/instructions/af-*`
   is written and existing ones are removed as orphans.
2. **Given** `agents: [copilot]`, **When** `factory sync` runs, **Then** `.github/instructions/af-*` is written.
3. **Given** core itself (both agents), **When** `factory sync --check` runs after the change, **Then** core has
   no `.github/instructions/af-*`.

---

### User Story 5 - A Copilot agent's Spec Kit command finds its Python (Priority: P3)

A Copilot agent runs a Spec Kit script. Because the agent's shell receives no VS Code terminal variables and
keeps no variable between commands (T-64), the always-on rule tells it to set `SPECKIT_PYTHON_EXECUTABLE` in the
same command, in the syntax of its shell.

**Why this priority**: Template resolution falls back or fails without it; the rule is small and verified by
T-64.

**Independent Test**: Read both `AGENTS.md` files and `docs/tech.md`: the rule shows the POSIX and the
PowerShell form, and `.vscode/settings.json` is described as serving only the human's terminal.

**Acceptance Scenarios**:

1. **Given** an agent whose tool has no repository `env`, **When** it runs a Spec Kit script, **Then** the rule
   it follows sets the variable in that same command.
2. **Given** a human's integrated terminal in VS Code, **When** it opens, **Then** it still gets the variable
   from `.vscode/settings.json`.

### Edge Cases

- The state script fails or the repository has no profile: the start hook output is still valid and says so;
  the session starts from the floor.
- Python is missing or named differently: the hook cannot start; the tool reports a failed hook and the floor
  applies (Claude Code ignores a failed start hook; Copilot treats a failed start hook as no context).
- The Copilot harness also reads `.claude/settings.json` hooks (documented for the CLI; T-64 saw VS Code not list
  them): the start context may arrive twice and the guard may run twice, its Claude-format answer possibly ignored there (fail open) while the Copilot hook file still guards; both are harmless.
- The guard is called with an input it does not recognise (another tool, no command): it makes no decision.
- `git push` on a branch with no upstream: resolved against the current branch only.
- A protected branch named in a refspec destination (`HEAD:develop`, `x:refs/heads/main`), a deletion
  (`:develop`, `--delete develop`, `-d main`) and a `+` refspec are all denied.
- `git commit --no-verify` is allowed while no commit-time hook exists; `git config core.hooksPath scripts/hooks`
  is allowed, any other value or `--unset` is denied.
- Product sync's own `--force-with-lease` runs in a GitHub workflow, not through an agent tool, so the guard
  never sees it.
- The release's tag push runs inside `scripts/release.py`, not as an agent's command, so the guard does not see
  it.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Both `AGENTS.md` files (core and the product template) MUST hold an always-on start rule: the
  first answer of a session runs the router and opens with what changed or needs attention and one to three
  recommendations; `/af-factory` or the word "menu" brings the guided path back.
- **FR-002**: The router `af-factory` MUST treat "menu" as a plain "what next", and its evals MUST include one
  case for it.
- **FR-003**: Both `AGENTS.md` files MUST tell an agent whose tool has no repository `env` to set
  `SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python` in the same command that runs a Spec Kit script, in a
  POSIX-shell and a PowerShell form; `docs/tech.md` MUST describe `.vscode/settings.json` as serving only the
  human's terminal.
- **FR-004**: The state script MUST accept a tool format (`claude` or `copilot`) that implies the brief state and
  prints it wrapped in that tool's start-hook output (Claude: the start event's additional context; Copilot: an
  object with `additionalContext`).
- **FR-005**: With a tool format, the state script MUST print valid hook output and exit successfully on every
  error, with one line saying the state could not be read.
- **FR-006**: The managed `.claude/settings.json` MUST run the state script offline in the Claude format as a
  start hook for new sessions only, and MUST run the guard before every shell command.
- **FR-007**: The Copilot target MUST write `.github/hooks/af-session.json` (the start event, the state script
  offline in the Copilot format, a POSIX-shell and a PowerShell command) and `.github/hooks/af-guard.json` (the
  tool event, the guard); no hook submits a prompt.
- **FR-008**: The guard MUST read one deny list that holds exactly the set of ADR-0088: a push to or deletion of
  `main` or `develop`, `--force`, `-f`, `--force-with-lease`, a `+` refspec, `--no-verify` on a push, overriding
  `core.hooksPath` (`-c` or `--config-env` on any git command; `git config … core.hooksPath` with a value other
  than `scripts/hooks` or with `--unset`), and `gh pr merge`.
- **FR-008a**: A test MUST fail when a git hook in `scripts/hooks/` has no `--no-verify` rule for the command it
  guards (`pre-push` → `git push`; a later `pre-commit` or `commit-msg` → `git commit`).
- **FR-009**: The guard MUST check every simple command of a compound command, skip leading `cd`, `env` and
  variable assignments, honour `git -C` and git's global options, and resolve a bare `git push` and `HEAD`
  against the current branch and its upstream.
- **FR-010**: The guard MUST read the Claude input, the Copilot input and the Copilot compatible input, and
  answer a deny in the matching output; on input it cannot parse, or any error, it MUST make no decision and
  exit successfully.
- **FR-011**: `permissions.deny` in `.claude/settings.json` MUST stay, and a test MUST fail when it does not
  cover a rule of the deny list.
- **FR-012**: The guard, its deny list and the start hook command MUST reach products as managed files.
- **FR-013**: The Copilot target MUST write `.github/instructions/af-*` only when the profile's agents does not
  list `claude`; otherwise these files MUST be treated as orphans and removed by `factory sync` and product sync.
- **FR-014**: The CI init smoke MUST assert the two Copilot hook files for a product with `copilot`, their
  absence with `agents: [claude]`, and `.github/instructions/af-*` only for a product with `copilot` alone.
- **FR-015**: `scripts/hooks/pre-push` MUST keep its behaviour, and `scripts/tests/test_pre_push.sh` MUST pass.
- **FR-016**: The register MUST record CR-024 and FR-63 (replacing FR-58), both `proposed`; FR-58 keeps its
  status.
- **FR-017**: `docs/` (tech, structure and architecture where they name the start, the guards or the Copilot
  files) and the roadmap row US-44 (Item "Session start and agent guards in both targets", status `done`) MUST
  change in the same pull request.

### Key Entities

- **Deny list**: the rules of ADR-0088, each with an id, the command it matches (git push target, push flag,
  refspec form, git option, `gh` subcommand) and a reason shown on a deny.
- **Start-hook output**: the brief state wrapped for one tool's start event.
- **Guard decision**: no decision, or a deny with the reason, in the asking tool's output shape.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In both tools, with no hook running, the first answer of a new session opens with the analysis
  and one to three recommendations (router eval and the pilot T-69).
- **SC-002**: Every denied form of ADR-0088 listed in the edge cases and scenarios is refused by the guard in
  all three input shapes, and none of the routine commands of a worker (US-46's allow list) is refused (tests).
- **SC-003**: Every start-hook call, in or outside a repository, ends successfully with valid hook output, and
  reading the state offline at the start never calls the network (tests).
- **SC-004**: A product with both agents has 0 `.github/instructions/af-*` files after sync; one with only
  `copilot` has one per policy domain (generator tests and the CI init smoke).
- **SC-005**: `permissions.deny` covers 100 % of the deny list (test).

## Assumptions

- The hook file formats follow the GitHub Copilot hooks reference, the VS Code hooks page and the Claude Code
  hooks reference as read on 2026-12-10; the Copilot shell tools are `bash` and `powershell`.
- The Copilot hooks cannot be tested live under the maintainer's policy (ADR-0105); they are checked by their
  generated form and by the guard's and script's tests on recorded inputs.
- Claude Code accepts plain JSON output from a start hook with exit 0; a failed or timed-out start hook does
  not block the session in either tool.
- The guard's job is a best effort (ADR-0088); the guarantee stays `pre-push`, CI, the merge train and, where
  the plan has them, the rulesets.
- Out of scope: a live test of the Copilot hooks (T-69, a re-run of the T-64 runbook), dropping `CLAUDE.md`
  (ADR-0103 option 3), and T-66's template docs beyond the two `AGENTS.md` rules.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #464 | issue body of 2026-12-10 | scope and acceptance |
| US-44 | `docs/roadmap.md`, E6 | the roadmap item |
| FR-58 | `docs/requirements/requirements.md` | Copilot parity; replaced by FR-63 through CR-024 |
| FR-59 | `docs/requirements/requirements.md` | the analysis-first session start |
| FR-60 | `docs/requirements/requirements.md` | the state script and its sync |
| ADR-0088 | accepted 2026-12-10 | the guards and the deny list |
| ADR-0090 | accepted 2026-12-10 | the always-on rule, `--brief`, the tool formats and the start hooks |
| ADR-0099 | accepted 2026-12-10 | the greeting's shape |
| ADR-0103 | accepted 2026-12-10 | no `.github/instructions` beside a Claude target |
| ADR-0104 | accepted 2026-12-10 | the same-command `SPECKIT_PYTHON_EXECUTABLE` rule |
| ADR-0105 | accepted 2026-12-10 | no hook runs under `ChatHooks = false` |
| ADR-0074 | accepted | the breaking-change signal |
| `docs/runbooks/copilot-harness-test.md` | T-64, 2026-12-10 | the harness facts |
| https://docs.github.com/en/copilot/reference/hooks-configuration | read 2026-12-10 | the Copilot hook file and its input and output |
| https://code.visualstudio.com/docs/agent-customization/hooks | read 2026-12-10 | VS Code's hook format and deny output |
| https://code.claude.com/docs/en/hooks | read 2026-12-10 | Claude Code's `SessionStart` and `PreToolUse` |
