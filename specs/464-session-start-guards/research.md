# Research: Session start and agent guards in both targets

## R1 – Hook formats

- **Decision**: Claude Code: `hooks.SessionStart` with matcher `startup` and `hooks.PreToolUse` with matcher
  `Bash` in `.claude/settings.json`, command hooks; output `{"hookSpecificOutput": {"hookEventName": …,
  "additionalContext": …}}` for the start and `{"hookSpecificOutput": {"hookEventName": "PreToolUse",
  "permissionDecision": "deny", "permissionDecisionReason": …}}` for a deny; input `tool_input.command`.
  Copilot: `.github/hooks/*.json` with `"version": 1` and camelCase events `sessionStart` and `preToolUse`,
  entries with `type: "command"`, `bash`, `powershell`, `cwd`, `timeoutSec`; start output
  `{"additionalContext": …}` (or `{}`); deny `{"permissionDecision": "deny", "permissionDecisionReason": …}`,
  `{}` for no decision; input `toolName` and `toolArgs` (a JSON string or an object), the start input has
  `source` (`startup`, `resume`, `new`).
- **Rationale**: the documented shapes (GitHub hooks configuration, VS Code hooks, Claude Code hooks, read
  2026-12-10); camelCase events select the camelCase payload in Copilot.
- **Alternatives**: PascalCase events in the Copilot file (Claude-compatible payload) – not documented for
  every event in VS Code; the guard still accepts that input shape.

## R2 – Exit codes and failure

- **Decision**: both scripts exit 0 in hook mode, always; a deny is expressed in JSON. Errors yield "no
  decision" (guard) or a valid start output with one line saying the state could not be read (state script).
- **Rationale**: Copilot treats a non-zero exit other than 2 as a failure that denies a tool call (fail closed);
  a best-effort guard must not block routine work (spec Q6) and a start hook must not disturb a session.
- **Alternatives**: exit 2 for a deny (works in both tools, but loses the structured reason in Copilot).

## R3 – Start hook: offline and new sessions only

- **Decision**: `--brief --format <tool> --offline`; Claude matcher `startup`; with `--format copilot` the
  script reads the hook input from stdin when stdin is not a terminal and prints `{}` for `source: "resume"`.
  The brief starts with one header line saying it was read offline at the session start and that the router's
  first run syncs `develop` and reads GitHub.
- **Rationale**: grilling Q2; `resume`, `clear` and compaction keep the context, and the router owns the sync.
- **Alternatives**: run online (fetch and `gh` twice per start); run on every source.

## R4 – Python in the hooks

- **Decision**: Claude `python3 "$CLAUDE_PROJECT_DIR/scripts/…"`; Copilot `bash: python3 scripts/…`,
  `powershell: python scripts/…`, `cwd: "."`.
- **Rationale**: grilling Q3; `$CLAUDE_PROJECT_DIR` keeps the path right when the session's directory differs.

## R5 – The deny list as data with examples

- **Decision**: `scripts/hooks/agent_guard.json` (schema 1) holds the protected branches and one rule per
  ADR-0088 item; a rule has an `id`, a `kind` the guard implements (`push-protected`, `delete-protected`,
  `push-option`, `push-plus-refspec`, `hooks-path`, `command`), its parameters, a `reason`, and `examples`
  (each denied by the guard; each marked whether `permissions.deny` denies it too). The test of
  `.claude/settings.json` asserts every rule has at least one example that `permissions.deny` denies and that
  every example marked so is denied; FR-008a's test maps each git hook in `scripts/hooks/` (`pre-push` → `git
  push`) to a `--no-verify` rule.
- **Rationale**: one list read by the guard and checked against the Claude layer (ADR-0088); examples keep the
  list, the guard and `permissions.deny` in step without a second copy of the list in a test.
- **Alternatives**: free-form globs or regexes in the list (would repeat the prefix weakness of
  `permissions.deny`); YAML (needs PyYAML in products' hooks).

## R6 – Parsing a command

- **Decision**: `shlex` with `punctuation_chars` splits on `&&`, `||`, `;`, `|`, `&` and line breaks; per simple
  command, leading `VAR=value` words and `env` (with its options) are dropped, `cd <dir>` changes the working
  directory for the following commands, `bash -c`/`sh -c` strings are parsed once more; git's global options
  are read (`-C`, `-c`, `--config-env`, `--git-dir`, `--work-tree`, `--no-pager`, …). For `git push`: options
  with values (`--repo`, `--receive-pack`, `--exec`, `-o`, `--push-option`) are skipped with their value;
  short-option clusters (`-uf`) are expanded; the first positional is the remote, the rest are refspecs. A
  refspec's destination is `dst` of `src:dst`, else `src`; `HEAD` resolves to the current branch;
  `refs/heads/` is stripped; `:dst` and `--delete`/`-d` are deletions; `+` marks a force. With no refspec
  (and no `--all`/`--mirror`), the destination is the current branch's upstream branch, else the current
  branch. `--all` and `--mirror` count as pushing every local branch, so a local `main` or `develop` makes them
  a push to a protected branch. Unbalanced quotes or any exception: no decision.
- **Rationale**: grilling Q6, clarify Q1–Q2; closes the bare-`git push` gap of ADR-0002.
- **Alternatives**: deny `--all`/`--mirror` outright (left to `permissions.deny`, coordinator Q5).

## R7 – Which tool calls the guard checks

- **Decision**: any call whose input carries a command string (Claude `tool_input.command`; Copilot `toolArgs`
  `command`), whatever the tool's name; other calls get no decision.
- **Rationale**: the Copilot shell tool names differ by platform (`bash`, `powershell`) and are not fully
  documented for VS Code; checking by the presence of a command is robust.

## R8 – Copilot target and instructions (ADR-0103)

- **Decision**: `CopilotTarget.render` writes `.github/instructions/af-*` only when `"claude" not in
  profile.agents`; it always writes `.github/hooks/af-session.json` and `.github/hooks/af-guard.json`;
  `existing()` lists `.github/hooks/af-*` too, so the files are checked and orphaned like the rest. Core (both
  agents) loses its `.github/instructions/af-*` at the next `factory sync`.
- **Rationale**: ADR-0103, ADR-0087; the orphan logic already removes unlisted `af-*` files.

## R9 – Where products get the always-on rules

- **Decision**: the start rule and the Spec Kit Python rule go into the managed block
  (`stacks/common/agents-block.md`), which product sync keeps current in every product; the template's "Start
  every session" keeps the bootstrap note and names the rule, and its `export` line goes. Core's own
  `AGENTS.md` carries both rules directly.
- **Rationale**: the template is written once by `factory init`; existing products (formula-maker,
  report-service) would never get a change there. The block reaches them at the next sync.
- **Alternatives**: the template only (existing products stay on the old start).

## R10 – Breaking-change signal

- **Decision**: title `feat!: #464 …`; the description says what a product does (nothing by hand).
- **Rationale**: ADR-0103 consequences, ADR-0074, grilling Q9.
