# Runbook: testing the VS Code Copilot harness (T-64)

The Copilot target (ADR-0086, ADR-0087), the start hooks (ADR-0090) and the workers (ADR-0091)
rest on facts that VS Code does not document for its Copilot harness. Roadmap item T-64 (#461,
FR-63) checks them on a real machine under a Copilot Business policy. This runbook records the
result of 2026-12-10 and says how to repeat the test after a VS Code or policy change.

## Setup of the run of 2026-12-10

| | |
|---|---|
| Platform | Windows 11 (`Windows_NT x64 10.0.26200`), the maintainer's machine |
| VS Code | 1.150.0 (user setup), commit `c1c08d4b`, 2026-12-08 |
| Copilot runtime | `@github/copilot` 1.0.122, `@microsoft/copilot-sdk` 2.0.10 (Help → About) |
| Harness and mode | Copilot (the default), Agent; "Interactive", "Manual permissions" |
| Session model | Claude Opus 5.5, effort Medium (the organisation's default is "Copilot Fusion", the automatic choice) |
| Plan | Copilot Business |
| Repository | a throwaway product from `factory init --product t64 --stack react --agents claude,copilot` at core `develop` 50d139e (US-42 merged), with the probes below; it predates `af-worker` (`c2e8af04`), so these results do not cover it – the Agents-window check below does |

"Developer: Policy Diagnostics" showed these account policies:

| Setting | Policy | Value |
|---|---|---|
| `chat.useHooks` | `ChatHooks` (Account) | `false`; the readiness report: "Copilot sessions skip repository, user, plugin and custom agent hooks, but still run hooks set by Copilot managed policy and the hooks of plugins it requires" |
| `chat.agentHost.claudeAgent.enabled` | `Claude3PIntegration` (Account) | `false` (managed settings `vscode.temporaryAllowLocalHarness`, `vscode.allowedHarnesses`) |
| `chat.agentHost.customTerminalTool.enabled` | `ChatAgentHostCustomTerminalTool` (Managed Settings: Server) | `false` (the default, pinned) |
| `chat.defaultModel` | `ChatDefaultModel` (Managed Settings: Server) | enforced |

No Agent Host sandbox was required by the enterprise.

## The test kit

Each probe holds its own codeword, so the agent's answer shows which file reached its context
without the agent opening files.

| Probe | File | Codeword |
|---|---|---|
| shared instructions | `AGENTS.md`, a section "T-64 probe" | AMBER-FINCH |
| Claude instructions | `CLAUDE.md` (after `@AGENTS.md`) | CEDAR-HERON |
| Claude path rule | `.claude/rules/t64-probe.md`, `paths: ["**/*.py"]` | COPPER-KESTREL |
| Copilot path instruction | `.github/instructions/t64-probe.instructions.md`, `applyTo: "**/*.py"` | GRANITE-OSPREY |
| skills | `.claude/skills/t64-claude-skill`, `.github/skills/t64-github-skill` | SILVER-WREN, BRONZE-GULL |
| agents | `.claude/agents/t64-claude-agent.md`; `.github/agents/t64-*.agent.md` | RUBY-STORK |
| start hooks | `.github/hooks/t64-session.json` (`sessionStart`), `SessionStart` in `.claude/settings.json` | IVORY-LYNX, JADE-OTTER |
| tool hook | `.github/hooks/t64-guard.json` (`preToolUse`, `allow` for one command) | – |
| prompt hook | `.github/hooks/t64-prompt.json` (`sessionStart`, `type: "prompt"`), copied in only for T5 | – |

Every hook calls a small script (PowerShell on Windows, Python elsewhere) that appends the event
name to `t64/markers.log` and prints the tool's output. The `.github/agents` probes are a
delegation chain `t64-level1` … `t64-level5` (each starts the next; `tools: [agent]`), a pair
`t64-instr-on` / `t64-instr-off` (with and without `include-custom-instructions: true`), an agent
with `model:` (`t64-model`), one that asks a question (`t64-asker`) and one that runs a command
(`t64-runner`). The product's `.vscode/settings.json` sets `SPECKIT_PYTHON_EXECUTABLE` through
`terminal.integrated.env.*` (ADR-0087).

To repeat: generate the throwaway product outside every repository from the core commit under
test, and before testing check that its `.github/agents` holds one `af-<name>.agent.md` for each
agent the profile selects – a product generated from an older commit lacks the agents added since
(Bug #582). An existing product gets new agents, such as `af-worker`, only through product sync from
a core release that contains them (`docs/runbooks/product-sync.md`). Build the same kit in it, open
it in VS Code, trust the folder, and run each step below in a new chat session (harness Copilot,
mode Agent), opened in the product's folder: a session sees only the custom agents of the folder it
was opened in. Delete the product afterwards; keep `~/.copilot/session-state` for the session record.

## Results

| Test | Question | Result | Evidence |
|---|---|---|---|
| T1 | Which Claude artefacts the Copilot harness reads | **Confirmed: all of them.** `CLAUDE.md` with its `@AGENTS.md` import, `.claude/rules` (with `paths`), `.claude/skills` and `.claude/agents` are read beside `AGENTS.md`, `.github/instructions`, `.github/skills` and `.github/agents` | see "T1 in detail" |
| T2 | `sessionStart` from `.github/hooks` and from `.claude/settings.json` | **Refuted under this policy.** Neither ran | `t64/markers.log` stayed empty over every session; no hook codeword in context; the Customizations → Hooks view lists `t64-session.json` and `t64-guard.json` as "Won't run", user hooks in `~/.copilot/hooks` as "Won't run" too, and does not list the `SessionStart` of `.claude/settings.json` at all |
| T3 | Three levels of delegation, the depth limit, `include-custom-instructions`, `model` | **Confirmed.** Four levels of subagents below the lead; `include-custom-instructions` and `model` are honoured | see "T3 in detail" |
| T4 | `ask_user`; questions from a subagent | **Lead: confirmed. Subagent: refuted** – a subagent has no question tool | see "T4 in detail" |
| T5 | `type: "prompt"` on `sessionStart` | **Refuted under this policy.** Listed as "Won't run"; a new session stayed empty | Customizations → Hooks |
| T6 | A background subagent's command outside the allowlist; `preToolUse` with `allow` | **The command waits for the human** (no cancel in Interactive mode); `preToolUse` not testable ("Won't run") | see "T6 in detail" |
| T7 | `SPECKIT_PYTHON_EXECUTABLE` through `.vscode/settings.json` in the agent's terminal | **Refuted.** The integrated terminal gets it, the agent's shell does not, and a value the agent sets does not carry to its next command | see "T7 in detail" |

### T1 in detail
- The `/` list and the Customizations view (Workspace) show every `af-*` and `speckit-*` skill
  once, loaded from `.github/skills/...`, and `t64-claude-skill` from `.claude/skills`; the agent
  picker shows `af-reviewer` once, from `.github/agents/af-reviewer.agent.md`, and
  `t64-claude-agent` from `.claude/agents`. **For the same name the `.github` copy wins and the
  `.claude` copy is hidden; a name only in `.claude` loads.**
- With no file open, the agent's context holds AMBER-FINCH **twice** (the `AGENTS.md` instruction
  and the `@AGENTS.md` import of `CLAUDE.md`) and CEDAR-HERON.
- The Git and Secrets rules (no `paths`, `applyTo: "**"`) are in the context **twice in full**:
  one copy from `.github/instructions/af-*.instructions.md` (with its front matter), one from
  `.claude/rules/af-*.md`. The view counts 12 instructions: 4 `.github/instructions/af-*`,
  4 `.claude/rules/af-*`, the 2 probes, `AGENTS.md` and `CLAUDE.md`.
- Path-scoped instructions of both formats are listed by path in a table of instruction files
  for `**/*.py`, without their content, even with `t64/probe.py` open; the agent opened both
  (GRANITE-OSPREY and COPPER-KESTREL) itself when it worked on `t64/probe.py`. `af-data-model` and
  `af-errors` appear in that table once per format.

### T3 in detail
- The lead started `t64-level1`; the result was `level-1 > level-2 > level-3 > level-4 > STOP:
  Maximum sub-agent depth of 4 reached. Complete this task without spawning further sub-agents.`
  Lead → worker → helper (two levels) fits with room to spare.
- `t64-instr-on` returned AMBER-FINCH and CEDAR-HERON, `t64-instr-off` returned none: without
  `include-custom-instructions: true` a subagent gets no `AGENTS.md` or `CLAUDE.md`.
- `t64-model` with `model: GPT-6.2 Sol`, started from a Claude Opus 5.5 session, called itself
  "ChatGPT by OpenAI", and the subagent's tool-call row read "t64-model · Run t64-model report ·
  GPT-6.2 Sol". The organisation's model policy does not stop an agent's `model`.
- A subagent's transcript opens as a read-only chat tab.

### T4 in detail
- One `ask_user` call with three questions renders as one card paged 1/3 with "Next": numbered
  options, a free-text "Enter custom answer" field, and multiple choice; the transcript keeps a
  "Question / Answered" row per question.
- `t64-asker` (a subagent) returned `asker: STOP: no question tool is available in this session`.
  Only the lead can ask the human.

### T6 in detail
- `git --version` from a subagent ran without a prompt (an automatically approved read-only
  command), so the test used `New-Item -ItemType File -Force t64\t6-probe.txt`.
- A foreground subagent's command shows its approval card in the **main** chat ("Run in terminal:
  … — Run probe command", "1 confirmation pending"); the subagent waits. The "Allow Once" menu
  offers "Allow New Item …", "Allow Exact Command …", "Always Allow New Item …" and
  "Always Allow Exact Command …". After "Allow Once" the command ran.
- A background subagent: the lead returned at once (the agent is listed in the Agents panel and
  the lead is notified when it ends); its approval card appears in the main chat ("Run probe
  command in background") and **kept waiting** for over a minute. After "Skip" the subagent
  returned `runner: STOP: The user denied permission …`, and the lead reported it.

### T7 in detail
- The integrated terminal (PowerShell) prints `SPK=scripts/speckit-python`.
- The agent's terminal prints `SPK=` for the same command: with
  `chat.agentHost.customTerminalTool.enabled = false` the harness runs commands with its own shell
  tool, which `terminal.integrated.env.*` does not reach.
- After `$env:SPECKIT_PYTHON_EXECUTABLE = 'scripts/speckit-python'` as one command, the next
  command still prints `SPK=`: every agent command is a new process. Only a variable set in the
  same command (`$env:X = …; <command>`) applies.

## The Agents window (Bug #582)
During the T-73 run of 2026-12-11 the VS Code **Agents window** (the agent host) offered
`af-reviewer` but not `af-worker` as a subagent, and the model fell back to the built-in `explore`.
A probe on the same machine and policy the same day (VS Code 1.150.0, commit `c1c08d4b`) found the
cause in the test bed, not in `factory sync`.

- **Before.** The T-64 product's `.github/agents` held `af-reviewer.agent.md` and the T-64 probes
  but no `af-worker.agent.md`: the product predates `af-worker` (see the setup above).
- **Probe.** The current generated `af-worker.agent.md` and eight agents `p582-*` that differ only
  in `tools`, each answering one fixed line: `[read, search, execute]` (as `af-reviewer`),
  `[read, edit, search, execute, agent, todo]` (as `af-worker`), that set without `todo`, without
  `agent` and without `edit`, `[agent]`, `[todo]`, and no `tools` field; then "Developer: Reload
  Window".
- **Agents window.** A new session in the product's folder, asked which agents it can use as
  subagents, listed the six built-ins (`explore`, `general-purpose`, `rubber-duck`, `code-review`,
  `research`, `security-review`), `af-reviewer`, `af-worker`, all eight `p582-*` and every T-64
  agent (`t64-claude-agent` from `.claude/agents` included). Asked to start `p582-full`, it ran it
  as a subagent, which answered its line exactly. Customizations → Agents listed the 21 workspace
  agents without a warning. A session opened by mistake in the parent folder listed only the six
  built-ins.
- **Editor chat** (Copilot, mode Agent, a new chat): the same list.
- Both surfaces also listed 21 entries `vscode-agent-<hash>` that Customizations → Agents does not
  show; they are VS Code's own.
- **Reading.** No `tools` value hid an agent in either surface – GitHub's custom-agents reference
  also says unrecognized tool names are ignored. The generated `af-worker` is offered in the
  Agents window as in the Editor chat, and an agent with its `tools` (`p582-full`) runs there as a
  subagent. The generator, the Copilot tool names and ADR-0091 stay unchanged.

Only agent names, the `tools` lines and the versions left the machine.

## What this changes for E6
- **Copilot reads the Claude files (T1).** In a product with both agents the always-on rules and
  `AGENTS.md` reach a Copilot session twice. This narrows what ADR-0087 has the Copilot target
  write; ADR-0103 (accepted 2026-12-10) decides it.
- **Spec Kit's Python in the Copilot agent (T7).** `.vscode/settings.json` serves only the human's
  integrated terminal, and an `export` the agent runs does not persist. ADR-0104 (accepted 2026-12-10)
  decides how the agent's commands get `SPECKIT_PYTHON_EXECUTABLE`.
- **Hooks (T2, T5, T6).** Under `ChatHooks = false` repository, user, plugin and custom-agent hooks
  are all skipped – narrower than ADR-0086 and ADR-0088 state (they say user hooks and hooks of
  plugins loaded from a folder still run; ADR-0105 corrects it); the floor of ADR-0090 and the
  guarantee of ADR-0088 carry the whole load. Hooks still have to be tested where a policy allows them.
- **Workers (T3, T4, T6).** ADR-0091 holds: nesting works to depth 4, `include-custom-instructions`
  is needed and honoured, a worker cannot ask the human and returns its question to the lead, and
  an unapproved command of a background worker waits for the human in the main chat. The `model`
  field works under this policy; ADR-0091 brings it back only through a new ADR.
- **The Agents window (Bug #582).** It offers the same custom agents as subagents as the Editor
  chat, `af-worker` included, and runs an agent with the worker's `tools` as a subagent, so the
  workers of ADR-0100 (FR-59) are not limited to the Editor chat (FR-58).

## The Copilot session record (for T-73)
A VS Code Copilot-harness session is stored in the Copilot runtime's home, the same layout as
Copilot CLI (on Windows `%USERPROFILE%\.copilot`):
- `session-state\<session uuid>\` per session: `events.jsonl`, `workspace.yaml`,
  `checkpoints\index.md`, `files\`, `research\`, and lock files `inuse.<pid>.lock`/`.hold` and
  `.workspace-fork.lock`; `session-state\.session-operation-locks\` holds `<uuid>.lock` files.
- `session-store.db` with `-wal` and `-shm` (SQLite in WAL mode; it has a `session_usage` table),
  and `chats\<uuid>`, `ide\`, `logs\`, `config.json`, `settings.json`,
  `vscode.session.metadata.cache.json`.
- Every line of `events.jsonl` has `type`, `data`, `id`, `timestamp`, `parentId`, and subagent
  events also `agentId` and `occurredAt`. Event types seen: `session.start`,
  `session.model_change`, `session.tool_baseline`, `session.usage_checkpoint`,
  `session.usage_record`, `instruction.update`, `system.message`, `user.message`,
  `assistant.turn_start`, `assistant.message`, `assistant.turn_end`, `tool.execution_start`,
  `tool.execution_complete`, `permission.requested`, `permission.completed`, `hook.start`,
  `hook.end`, `subagent.selected`, `subagent.configured`, `subagent.started`,
  `subagent.completed`.
- `data` fields: `session.start` – `sessionId`, `version`, `producer`, `copilotVersion`,
  `startTime`, `selectedModel`, `reasoningEffort`, `contextTier`, `context`,
  `githubMcpToolConfig`, `remoteSteerable`, `alreadyInUse`, `managedModelControls`,
  `providerRouting`; `session.model_change` – `newModel`, `reasoningEffort`, `contextTier`,
  `source`, `managedModelControls`; `session.usage_record` – `apiCallIdFromUsageId`, `usage`;
  `subagent.started` – `toolCallId`, `agentName`, `agentDisplayName`, `agentDescription`,
  `model`, `interactionId`, `taskModelSource`, `modelSelectionSource`, `resumable`,
  `agentType`, `executionMode`; `hook.start` – `hookInvocationId`, `hookType`, `input`
  (`parentToolCallId`); `hook.end` – `hookInvocationId`, `hookType`, `success` (`output`,
  `parentToolCallId`).
- The runtime records `hook.start`/`hook.end` for `sessionStart`, `userPromptSubmitted` and
  `userPromptTransformed` with `success=True` even though no repository hook ran: these are its
  own hook pipeline, not a sign that `.github/hooks` ran.

Only names, sizes and field names were read; no message content left the machine.

### Verified for the execution record (T-73, 2026-12-11)
T-73 (#495, spec 495) checked the record of one real session against the Copilot adapter of the session
sources: VS Code 1.150.0 (commit `c1c08d4b`), Copilot runtime `1.0.122-unstable.r48192117278.g64d038d`, the VS
Code **Agents window** (the agent host: `workspace.yaml` `client_name: vscode-agent-host`, `session.start`
`producer: copilot-agent`), Windows 11, Claude Opus 5.5 (medium). The session ran a terminal command, a skill the
model invoked, `/speckit-specify`, a subagent and a closing prompt. What the adapter reads
(`specs/495-copilot-verified-source/contracts/copilot-session-record.md`):
- **Usage**: one `session.usage_record` per API call, `data.usage` with `model` (`claude-opus-5.5`,
  `gpt-6-luna`), `inputTokens` (fresh input + `cacheReadTokens` + `cacheWriteTokens`, on every call),
  `outputTokens`, `cacheReadTokens`, `cacheWriteTokens`, `initiator` (`user`, `agent`, `sub-agent`) and
  `accounting.usageId`; no 5-minute / 1-hour split of the cache writes. `session.shutdown`
  `data.modelMetrics` holds totals of the main model only, and closing VS Code appends a `session.shutdown`
  to every older session. `session-store.db` (`assistant_usage_events`) repeats the per-call counts.
- **Steps**: `skill.invoked` `data.name` with `trigger: user-invoked` for a slash command and
  `trigger: agent-invoked` for a skill the model loads with its `skill` tool. Both paths are marked, so Copilot
  steps are measured. A later Copilot version that drops either marker re-opens this (spec 495, clarify).
- **Subagents**: every line of a subagent, its `session.usage_record` and its own `user.message` included,
  carries `agentId`.
- **Branch**: only `session.start` `data.context.branch` (and `workspace.yaml` `branch`); no per-event branch.
- **Not seen**: `assistant.usage`, usage counts directly under `data`.
- In the Agents window the custom agent `af-worker` was not offered as a subagent (only `af-reviewer`); the
  model used the built-in `explore` subagent. The record shows the agent's question about it
  (`human_response.recorded`) but no event that lists or rejects custom agents (Bug #582).

**The metadata-only method.** A throwaway script on the machine of the session reads the newest session that
has a user message (by its start time, since closing VS Code changes every session's file), writes every
field name, type, time, model and count, and replaces every prompt, answer, tool argument and output with
`<str:N>`, keeping only AI Factory skill and agent names and tag names inside a redacted string; the
`workspace.yaml` `name` (the start of the first prompt) is redacted. The skeleton is checked for words of the
prompts before it leaves the machine; the fixture takes from it only field names, types and model names.
