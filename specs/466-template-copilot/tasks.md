---

description: "Task list for T-66: Copilot beside Claude in the product template and docs, and the one-time VS Code step"
---

# Tasks: Copilot beside Claude in the product template and docs, and the one-time VS Code step

**Input**: Design documents from `specs/466-template-copilot/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: requested by the spec (FR-012, FR-013) and quickstart step 6: the `vscode` states on a scratch home,
the runbook's allowlist block against commands, and a `factory init` test of the fresh product.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US4 of spec.md)

---

## Phase 1: Setup

No setup: no new dependency or project structure (plan.md, Technical Context).

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: no test of the state reader may read the real user's VS Code settings (spec FR-013, research R8).

- [X] T001 In `scripts/tests/test_factory_status.py`, give the module-level `ENV` a scratch `HOME` (a temporary
  directory created once for the module and removed at exit) and drop `XDG_CONFIG_HOME` and `APPDATA`; run the
  whole file to confirm nothing else depends on the real home.

**Checkpoint**: the state reader's tests run against an empty home.

---

## Phase 3: User Story 1 - A Copilot user sets up VS Code once from one runbook (Priority: P1) 🎯 MVP

**Goal**: core's `docs/runbooks/vscode-copilot.md` with the surfaces, the approvals mode, the allowlist block for
user settings, the approve-when-asked list, the hooks check and the check of the step (spec FR-001–FR-003).

**Independent Test**: the runbook test parses section 2's block and checks it against the routine commands and the
commands that must ask; a read against the VS Code docs of 2026-12-11 and T-64.

### Tests for User Story 1

- [X] T002 [P] [US1] Write `scripts/tests/test_vscode_runbook.py`: read `docs/runbooks/vscode-copilot.md`, assert
  the section headings of `contracts/runbook.md` (anchors `#2-the-allowlist`, `#5-check`), extract the one
  ```` ```jsonc ```` block of section 2, parse it as JSON with comments through `factory_status`'s reader, assert
  its keys equal the allowlist block of `data-model.md` (Allowlist block) with every value `true` and the marker
  `/^git status\b/` among them, and that each routine command (`git status`, `git diff --stat`, `git log --oneline
  -3`, `git commit -m "feat: #1 x"`, `git switch -c feat/1-x`, `git branch --show-current`, `gh pr view 1`,
  `gh run list`) matches a key while `git push origin feat/1-x`, `git push -u origin develop main`,
  `git commit --no-verify -m x`, `gh pr create`, `gh pr merge 1`, `python3 scripts/factory_status.py --json`,
  `uv run generator/factory_sync.py` and `SPECKIT_PYTHON_EXECUTABLE=scripts/speckit-python
  .specify/scripts/bash/check-prerequisites.sh --json` match none (the keys' `/…/` bodies with Python's `re`; the
  patterns use only syntax both engines share).

### Implementation for User Story 1

- [X] T003 [US1] Write `docs/runbooks/vscode-copilot.md` per `contracts/runbook.md`: intro (once per machine,
  default profile, user settings not `.vscode/settings.json` – ADR-0091, ADR-0104), `## Surfaces` (Editor chat
  verified by T-64; the Agents window: the coordinator's sentence of 2026-12-11 – the same custom agents, `af-worker` included, #582 – and no other claim;
  user settings live where VS Code's UI runs), `## 1. Approvals mode` (Manual permissions, never Allow all or
  `chat.tools.global.autoApprove`, ADR-0105), `## 2. The allowlist` (Preferences: Open User Settings (JSON), merge
  the block of `data-model.md` Allowlist block into `chat.tools.terminal.autoApprove`, subcommands matched one by
  one, best effort, no broad entries), `## 3. Approve when asked` (research R6: scripts, Spec Kit, push, pull
  request; Allow Once, never Always Allow; why per group; the ADR-0100 line; a background worker's prompt waits in
  the main chat, T-64 T6), `## 4. Hooks` (research: trust, Customizations → Hooks, Policy Diagnostics,
  ADR-0088/0090/0105), `## 5. Check` (the `vscode` entry's states and causes of `data-model.md`).

**Checkpoint**: T002 passes; the runbook stands alone.

---

## Phase 4: User Story 2 - The setup list reports the VS Code step from this machine (Priority: P1)

**Goal**: `scripts/factory_status.py` decides `vscode` from this machine's VS Code user settings – `done`, `n/a` or
unknown, never `todo` (spec FR-004–FR-007, `contracts/vscode-step.md`).

**Independent Test**: the state reader on a scratch home reaches every state and cause; the gate never names
`vscode`.

### Tests for User Story 2

- [X] T004 [US2] In `scripts/tests/test_factory_status.py` (after T001), replace the pending-item assertions
  (`T-66 (#466)`) with the states of `data-model.md` (Setup step `vscode`, Precedence and the cause table): no
  copilot → `n/a` (unchanged); copilot and no settings file → `n/a` "no VS Code user settings on this machine";
  the block's marker → `done` with `reason` `null`; marker as `{"approve": true}` → `done`; marker missing, marker
  `false`, `chat.tools.global.autoApprove: true`, `chat.defaultConfiguration.approvals: "allowAll"`,
  `chat.tools.terminal.enableAutoApprove: false`, a file that is not JSON, a top-level array, an allowlist that is not an object → unknown with each
  cause's reason; a file with `//` and `/* */` comments, a `//` inside a string and trailing commas → parsed;
  only `Code - Insiders` holding the block → `done`; Stable broken and Insiders `done` → `done`; the marking
  `setup-not-applicable: {vscode: …}` wins; `runbook` is `docs/runbooks/vscode-copilot.md#2-the-allowlist`; the
  gate `setup-incomplete` absent in every case. Write the settings under the scratch home at the running OS's
  path (research R1).
- [X] T005 [P] [US2] In `scripts/tests/test_factory_status.py`, unit-test the settings path function by importing
  `scripts/factory_status.py` (importlib): macOS, Linux (with and without `XDG_CONFIG_HOME`) and Windows (with and
  without `APPDATA`) give the paths of research R1 for `Code` and `Code - Insiders`, in that order.

### Implementation for User Story 2

- [X] T006 [US2] In `scripts/factory_status.py`: add the JSON-with-comments reader (research R2), the settings
  path function (research R1, `sys.platform` and `os.environ`), and `vscode_fact(local)` returning the state and
  reason of `data-model.md` (Setup step `vscode`: Precedence, causes in order; VS Code user settings fields);
  call it from `local_decision` after the copilot test; set the `vscode` entry of `SETUP_STEPS` to the check text
  and `runbook` of `data-model.md`; remove `PENDING` and both of its uses (`local_decision`, `compute_setup`);
  update the comment above `SETUP_STEPS`.
- [X] T007 [US2] Edit `skills/af-setup/references/steps.md` (the `vscode` row: link
  `docs/runbooks/vscode-copilot.md#2-the-allowlist`, one action – paste the block of section 2 into the VS Code
  user settings and keep Manual permissions –, no yes, check: the setup list's `vscode` `done`; the step is never
  `todo`) and the `vscode` gotcha of `skills/af-setup/SKILL.md` (checked on this machine, never `todo`; an unknown
  `vscode` is named at the end of the run with its one action); edit rules 4–5 of
  `skills/af-factory/references/status.md` (the `vscode` check from the user settings, no pending items); run
  `uv run generator/factory_sync.py` to regenerate the copies.
- [X] T008 [US2] Edit the setup list paragraph of `docs/tech.md` (FR-60 section): the `vscode` check, its states,
  never `todo`, the runbook; drop the `PENDING` sentence.

**Checkpoint**: T004 and T005 pass; `python3 scripts/factory_status.py --json` in this worktree shows `vscode`.

---

## Phase 5: User Story 3 - A fresh product describes both tools (Priority: P2)

**Goal**: the template's `AGENTS.md`, `docs/tech.md`, `docs/structure.md`, `docs/runbooks/bootstrap.md` and the
constitution template name the Copilot files and the VS Code step (spec FR-008–FR-010, FR-012).

**Independent Test**: `factory init` into a scratch directory; the files name both tools; the smokes pass.

### Tests for User Story 3

- [X] T009 [US3] In `generator/tests/test_init.py` (class `Cli`, real core template, `--skip-speckit`): a fresh
  product's `AGENTS.md` names `.github/skills/af-*`, `.github/agents/af-*`, `.github/hooks/af-*`,
  `.github/instructions/af-*`, `.github/skills/speckit-*`, `/af-factory` and `docs/runbooks/vscode-copilot.md`;
  its `docs/tech.md` and `docs/structure.md` name `.github/skills/af-*`; its `docs/runbooks/bootstrap.md` has step
  `9. **VS Code with Copilot**` naming `docs/runbooks/vscode-copilot.md`; and (class `CoreSpeckitLayers`) the
  constitution template's principle VII names `.github/skills/af-*`.

### Implementation for User Story 3

- [X] T010 [P] [US3] Edit `stacks/common/template/AGENTS.md`: the header note and the "never edit" list name
  both targets' generated files, each tagged with its target (`.github/instructions/af-*` only without the target
  `claude`, ADR-0103) and `.github/skills/speckit-*`; "Start every session" names the entry `/af-factory` in both
  tools; "Setup (once per clone)" gains the line for the VS Code step (ai-factory-core
  `docs/runbooks/vscode-copilot.md`, setup step `vscode`).
- [X] T011 [P] [US3] Edit `stacks/common/template/docs/tech.md` (row "Agent files": both targets' files) and
  `stacks/common/template/docs/structure.md` (the `.claude/` and `.github/` rows and the managed/generated list,
  and a row for the existing template file `.vscode/settings.json`).
- [X] T012 [P] [US3] Add step 9 "VS Code with Copilot" to `stacks/common/template/docs/runbooks/bootstrap.md`
  after step 8 (no renumbering): each human who works with Copilot in VS Code, once per machine; ai-factory-core
  `docs/runbooks/vscode-copilot.md`; the setup step `vscode` reads it.
- [X] T013 [US3] Edit principle VII of `speckit/presets/ai-factory-base/templates/constitution-template.md` (the
  generated Copilot files beside the Claude ones, `.github/skills/speckit-*`), then reinstall the preset at the pin
  as `docs/tech.md` says (`specify preset remove` / `preset add --dev`, bundle refresh) so
  `.specify/presets/ai-factory-base/` matches; `check_speckit_drift.py --offline` passes.

**Checkpoint**: T009 passes; the react template smoke passes.

---

## Phase 6: User Story 4 - Core's docs name the Copilot files beside the Claude ones (Priority: P3)

**Goal**: `policies/README.md`, `docs/structure.md`, `docs/tech.md` and af-orchestrate's pointer are current
(spec FR-011).

**Independent Test**: no "planned (E6" for Copilot and no T-66 placeholder in these files.

- [X] T014 [P] [US4] Edit `policies/README.md` "Where a rule reaches": the GitHub Copilot row – with the Claude
  target the Copilot harness reads `.claude/rules/af-*`, without it `.github/instructions/af-*`, from `factory
  sync` (ADR-0103, T-64).
- [X] T015 [P] [US4] Edit `docs/structure.md` (the runbook in the `docs/runbooks/` tree) and `docs/tech.md` (the
  `.claude/settings.json` row: Copilot's approvals in user settings, `docs/runbooks/vscode-copilot.md`; the Agents
  row if it needs the runbook).
- [X] T016 [P] [US4] Edit `skills/af-orchestrate/SKILL.md` (the approvals pointer names core's
  `docs/runbooks/vscode-copilot.md` instead of "core T-66") and regenerate with `uv run generator/factory_sync.py`.

---

## Phase 7: Polish & Cross-Cutting Concerns

- [X] T017 Set T-66 to `done` in `docs/roadmap.md` through the `af-roadmap` skill.
- [X] T018 Search core and the template for stale text: "planned (E6", "until T-66", "T-66 (#466)", "once T-66",
  `PENDING` (outside specs and the dashboard fixture); fix what this item owns.
- [X] T019 Run the checks of `AGENTS.md` "Checks" that this change touches: unit tests (`scripts/tests`, generator
  tests), `factory_sync.py --check`, `check_speckit_drift.py --offline`, `check_doc_ids.py --base origin/develop`,
  `check_must_coverage.py --list`, `check_sources.py`, `check_spec_artifacts.py`, the react template smoke and the
  init smoke; quickstart steps 1–4.

---

## Dependencies & Execution Order

- T001 before T004 and T005 (scratch home).
- US1: T002 and T003 together (the test reads the runbook); T002 uses the reader of T006 – write T006's reader
  first or run T002 after T006.
- US2: T004/T005 (tests first) → T006 → T007, T008.
- US3: T009 first; T010–T012 in parallel; T013 alone (preset reinstall).
- US4: T014–T016 in parallel; T016 and T007 both regenerate – run `factory_sync.py` once after both.
- Polish after all stories.

## Parallel Example

```text
US3: T010 (AGENTS.md), T011 (template docs), T012 (bootstrap.md) – different files
US4: T014 (policies/README.md), T015 (core docs), T016 (af-orchestrate)
```

## Implementation Strategy

1. T001, then US2's tests and reader (T004–T006), then US1 (T002–T003) – the runbook test reuses the reader.
2. US2's skill and doc lines (T007–T008).
3. US3 (template) and US4 (core docs), then polish and the full checks.
