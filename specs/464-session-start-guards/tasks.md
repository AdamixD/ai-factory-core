---

description: "Task list for the session start and the agent guards in both targets"
---

# Tasks: Session start and agent guards in both targets

**Input**: Design documents from `specs/464-session-start-guards/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: included – the spec's success criteria are verified by tests (SC-002 to SC-005) and core requires a
test for every script it ships.

**Organization**: grouped by user story (spec.md US1–US5).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependency on an unfinished task)
- **[Story]**: the user story of spec.md the task serves

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: the requirement records the change rests on

- [X] T001 Record CR-024 (type change, FR-58 → FR-63, issue #464, status `proposed`) in docs/requirements/changes.md and append FR-63 (proposed; Source starts with CR-024; FR-58's text with `.github/instructions` only when `claude` is not among the agents) to docs/requirements/requirements.md, leaving FR-58 `accepted` (spec FR-016; `af-requirements` workflow)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: nothing blocks every story; the deny list (US3) and the state script format (US2) are independent.

(none)

---

## Phase 3: User Story 1 – A session opens with the analysis in either tool, without hooks (Priority: P1) 🎯 MVP

**Goal**: the always-on start rule in core's `AGENTS.md`, the product block and the template; "menu" in the router.

**Independent Test**: read both `AGENTS.md` files and the block; the router eval for "menu" expects the greeting.

- [X] T002 [P] [US1] Rewrite "Start every session" in AGENTS.md: the first answer runs the router (`af-factory`, which reads `factory_status.py --json`) and opens with what changed or needs attention and one to three recommendations (GR-CHAT-001, ADR-0099); `/af-factory` or the word "menu" brings the guided path back; a start hook's brief state, where one ran, is context, not a substitute for the router's first run (spec FR-001)
- [X] T003 [P] [US1] Add the session-start rule to the managed block in stacks/common/agents-block.md (every product gets it at the next product sync; research R9) and shorten "Start every session" in stacks/common/template/AGENTS.md to the bootstrap note plus a pointer to that rule (spec FR-001)
- [X] T004 [P] [US1] In skills/af-factory/SKILL.md step 2, treat "menu" as a plain "what next" (the greeting of step 4) (spec FR-002)
- [X] T005 [US1] Append one eval case `en-menu` to skills/af-factory/evals/evals.json: mid-session the human types "menu"; expected the greeting shape (analysis, one to three recommendations, "add your own") (spec FR-002)

**Checkpoint**: US1 complete – the floor works in both tools without hooks.

---

## Phase 4: User Story 3 – One deny list guards both tools (Priority: P1)

**Goal**: `agent_guard.py` with its list, wired in Claude Code; the Copilot wiring comes with US2's target change (T017).

**Independent Test**: `python3 -m unittest scripts.tests.test_agent_guard scripts.tests.test_claude_settings`.

### Tests for User Story 3

- [X] T006 [P] [US3] Write scripts/tests/test_agent_guard.py: every example of every rule is denied with that rule's id in both `--format` shapes and in all three input shapes of data-model.md GuardInput (Claude `tool_input.command`, Copilot `toolArgs` as object and as JSON string, PascalCase alias); every row of contracts/agent-guard.md; the routine commands of scripts/tests/test_claude_settings.py `ROUTINE` get no decision; bare `git push` / `HEAD` on a temporary repository on `develop`, on a work branch with upstream `origin/develop`, and with no upstream; `--all` with and without a local `develop`; `cd`, `env`, `VAR=`, `bash -c`, `git -C`; unparseable input, input without a command, a broken list and a failing git all give no decision with exit 0 (spec FR-008–FR-010, SC-002)
- [X] T007 [P] [US3] Extend scripts/tests/test_claude_settings.py: every rule of scripts/hooks/agent_guard.json has at least one example with `settings: true`, and every such example is denied by `permissions.deny` (the existing matcher); every git hook in scripts/hooks/ (`pre-push` → `git push`; `pre-commit`/`commit-msg` → `git commit`) has a `push-option`/`--no-verify` rule for its command; `.claude/settings.json` wires `hooks.PreToolUse` (matcher `Bash`) to the guard with `--format claude` and `hooks.SessionStart` (matcher `startup`) to the state script per contracts/hook-files.md (spec FR-006, FR-008a, FR-011, SC-005)

### Implementation for User Story 3

- [X] T008 [P] [US3] Create scripts/hooks/agent_guard.json with the seven rules of data-model.md (data-model.md DenyList.schema, DenyList.protected-branches, DenyList.rules[].id, DenyList.rules[].kind, DenyList.rules[].options, DenyList.rules[].allowed, DenyList.rules[].argv, DenyList.rules[].reason, DenyList.rules[].examples[]), each with denied examples and their `settings` flag (spec FR-008)
- [X] T009 [US3] Create scripts/hooks/agent_guard.py (standard library, executable): load and validate the list (data-model.md DenyList validation), read the hook input (data-model.md GuardInput), parse the command per research.md R6 (shlex with punctuation, `cd`/`env`/assignments, `bash -c`, git global options, push options with values, short clusters, refspecs, `--delete`/`-d`, bare push via `git symbolic-ref` and `@{u}` in the input's `cwd`, `--all`/`--mirror` via local branches), match rules in list order, answer per data-model.md GuardDecision for `--format claude|copilot`, exit 0 always (spec FR-008–FR-010)
- [X] T010 [US3] Add `hooks.PreToolUse` (matcher `Bash`, guard with `--format claude`, timeout 10) to .claude/settings.json per contracts/hook-files.md, keeping `env`, `permissions.allow` and `permissions.deny` unchanged unless T007 shows a rule without a covering deny entry (then add the narrowest deny glob) (spec FR-006, FR-011)
- [X] T011 [US3] Add `scripts/hooks/agent_guard.py` and `scripts/hooks/agent_guard.json` to the `managed:` list of stacks/common/stack.yaml next to `scripts/hooks/pre-push` (spec FR-012)
- [X] T012 [US3] Run `bash scripts/tests/test_pre_push.sh` and confirm scripts/hooks/pre-push is unchanged (spec FR-015)

**Checkpoint**: US3 complete in Claude Code; the guard is ready for the Copilot hook file.

---

## Phase 5: User Story 2 – Where hooks run, the start hook puts the brief state into the session (Priority: P2)

**Goal**: `factory_status.py --format`, the Claude start hook and the Copilot hook files.

**Independent Test**: `python3 -m unittest scripts.tests.test_factory_status` (class HookFormat) and the generator tests.

### Tests for User Story 2

- [X] T013 [P] [US2] Add class HookFormat to scripts/tests/test_factory_status.py: `--format claude` and `--format copilot` (with and without `--brief`) print one JSON object per data-model.md StartHookOutput whose text is the header plus the `--brief` text; outside a repository, without a profile, with `--json`, with an unknown value and with a forced exception the output is valid with a `State not read:` line and exit 0; `--format copilot` with stdin `{"source": "resume"}` prints `{}`, with `startup`/`new`/empty/broken stdin prints the context; with `--offline` no `gh` stub is called (spec FR-004, FR-005, SC-003)
- [X] T014 [P] [US2] Extend generator/tests/test_copilot.py: the target writes .github/hooks/af-session.json and .github/hooks/af-guard.json exactly per contracts/hook-files.md for every profile with `copilot`; `existing()` reports `.github/hooks/af-*` but not `.github/hooks/speckit.json`; a Claude-only profile makes them orphans (spec FR-007)

### Implementation for User Story 2

- [X] T015 [US2] Implement `--format claude|copilot` in scripts/factory_status.py per contracts/factory-status-format.md: implies `--brief`; header line (research.md R3); JSON wrapping per data-model.md StartHookOutput.claude and StartHookOutput.copilot; stdin `source` for copilot; every error, including argument errors when `--format` is present, yields valid output and exit 0; update the module docstring and usage (spec FR-004, FR-005)
- [X] T016 [US2] Add `hooks.SessionStart` (matcher `startup`, the state script offline with `--format claude` and `--root "$CLAUDE_PROJECT_DIR"`, timeout 30) to .claude/settings.json per contracts/hook-files.md (spec FR-006)
- [X] T017 [US2] Write .github/hooks/af-session.json and af-guard.json from generator/factory/targets/copilot.py (constants rendered as JSON with a trailing newline, contracts/hook-files.md), list `.github/hooks/af-*` in `existing()`, and update the module docstring (spec FR-007)
- [X] T018 [P] [US2] Document `--format` in skills/af-factory/references/status.md (the start hooks call it; the router keeps `--json`)

**Checkpoint**: US2 complete – both tools carry the start hook; Copilot carries the guard hook (US3 in Copilot).

---

## Phase 6: User Story 4 – A Copilot session sees every rule once (Priority: P2)

**Goal**: ADR-0103 in the Copilot target, core's files and the init smoke.

**Independent Test**: generator tests for both profiles; `uv run generator/factory_sync.py --check`.

- [X] T019 [P] [US4] Extend generator/tests/test_copilot.py: with `agents: [claude, copilot]` (and the default) no `.github/instructions/af-*` is rendered and existing ones are orphans removed by sync; with `agents: [copilot]` they are rendered as before; adjust the existing instruction tests to a `[copilot]` profile, and the product manifest test in generator/tests/test_product_sync.py (hook files recorded, no instructions beside claude) (spec FR-013, SC-004)
- [X] T020 [US4] In generator/factory/targets/copilot.py render `.github/instructions/af-*` only when `"claude" not in profile.agents` (research.md R8) and say so in the docstring (spec FR-013)
- [X] T021 [US4] Run `uv run generator/factory_sync.py` in core: it removes .github/instructions/af-* and writes .github/hooks/af-session.json and af-guard.json; then `uv run generator/factory_sync.py --check` passes (spec FR-013)
- [X] T022 [US4] Update the init smoke in .github/workflows/ci.yml: the both-agents product asserts the two hook files (`grep` their commands) and no `.github/instructions`; the Claude-only product asserts no `.github/hooks/af-*`; add a step that inits a product with `--agents copilot` (no stack, `--skip-speckit`) and asserts `.github/instructions/af-git.instructions.md` with `applyTo: "**"` and both hook files (spec FR-014)

**Checkpoint**: US4 complete – the breaking part is in place.

---

## Phase 7: User Story 5 – A Copilot agent's Spec Kit command finds its Python (Priority: P3)

**Goal**: the same-command `SPECKIT_PYTHON_EXECUTABLE` rule (ADR-0104).

**Independent Test**: read AGENTS.md, the block and docs/tech.md.

- [X] T023 [P] [US5] In AGENTS.md replace "other agents and terminals run `export SPECKIT_PYTHON_EXECUTABLE=…`" with the rule: an agent whose tool has no repository `env` sets `SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python` in the same command as the Spec Kit script (`SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python <script>` in a POSIX shell, `$env:SPECKIT_PYTHON_EXECUTABLE='scripts/speckit-python'; <script>` in PowerShell); a human's terminal gets it from `.vscode/settings.json` or runs the `export` once (spec FR-003)
- [X] T024 [P] [US5] Put the same rule into stacks/common/agents-block.md and remove the `export` line from stacks/common/template/AGENTS.md (research.md R9) (spec FR-003)

---

## Phase 8: Polish & Cross-Cutting Concerns

- [X] T025 [P] Update docs/tech.md: the Spec Kit Python row (ADR-0104; `.vscode/settings.json` serves only the human's terminal), the Copilot target output (hooks; instructions only without `claude`, ADR-0103), the guards table (the agent guard row: list, parsing, fail open, both tools, ADR-0088, ADR-0105), the session start (`--format`, the start hooks, ADR-0090/0099) (spec FR-017)
- [X] T026 [P] Update docs/structure.md: `scripts/hooks/agent_guard.py` and `agent_guard.json`, `.github/hooks/af-*` as generated files of the Copilot target, `.github/instructions/af-*` only without `claude` (spec FR-017)
- [X] T027 [P] Append "agent guard" and "start hook" to docs/GLOSSARY.md (append only)
- [X] T028 [P] Update the roadmap row US-44 in docs/roadmap.md: Item "Session start and agent guards in both targets", details in Notes (spec 464), status `done` (spec FR-017)
- [X] T029a [P] Update the "Router and repository state" bullet of docs/architecture.md: the always-on start rule as the floor, the offline start hooks of both tools where hooks run, and the agent guard over one deny list as a best-effort layer above `pre-push`, CI and the merge train (ADR-0088, ADR-0090, ADR-0105) (spec FR-017)
- [X] T029 Update the generated-files lists in AGENTS.md and stacks/common/template/AGENTS.md if they name `.github/instructions/af-*` without the ADR-0103 condition, and add `.github/hooks/af-*` to the generated files (spec FR-017)
- [X] T030 Run the checks of AGENTS.md "Checks": check_doc_ids, check_speckit_drift --offline, factory_sync --check, check_must_coverage --list, check_sources, the scripts and generator unit tests, test_pre_push.sh, test_check_spec_artifacts, check_commits and check_breaking with the planned `feat!` title, and the init smoke commands locally (quickstart.md 1–5)

---

## Dependencies & Execution Order

- Phase 1 (T001) first: the spec's Sources cite CR-024 and FR-63.
- US1 (T002–T005), US3 (T006–T012), US5 (T023–T024) are independent of each other; T002/T023 both edit
  AGENTS.md and T003/T024 both edit the block and the template – do them in one sitting per file.
- US2 needs T009 (the guard exists) before T017's guard hook is meaningful; T016 and T010 both edit
  .claude/settings.json (sequential).
- US4 T020 edits copilot.py after T017 (same file); T021 after T017 and T020; T022 after T021.
- Polish after all stories; T030 last.

## Parallel Example

```text
T002, T003, T004 (US1) | T006, T007, T008 (US3) | T013, T014 (US2 tests) | T023/T024 after T002/T003
```

## Implementation Strategy

MVP: T001 + US1 (the floor) + US3 (the guard in Claude Code). Then US2 (start hooks, Copilot hook files), US4
(ADR-0103, breaking), US5 (ADR-0104), polish and the full checks.
