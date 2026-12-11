# Research: Copilot beside Claude in the product template and docs, and the one-time VS Code step

Sources: VS Code documentation read 2026-12-11 (https://code.visualstudio.com/docs/agents/run/approvals,
/docs/agents/reference/ai-settings, /docs/agent-customization/hooks, /docs/configure/settings); T-64
(`docs/runbooks/copilot-harness-test.md`); spec 513 (the setup list); the grilling and clarify of the spec.

## R1 – Where VS Code keeps the user settings

- **Decision**: per OS, for the editions `Code` and `Code - Insiders`, the default profile's
  `User/settings.json` under: macOS `$HOME/Library/Application Support/<edition>/`; Linux
  `${XDG_CONFIG_HOME:-$HOME/.config}/<edition>/`; Windows `%APPDATA%\<edition>\`. Home and the variables come
  from the environment (`HOME`, `XDG_CONFIG_HOME`, `APPDATA`); a missing variable gives no path for that OS.
- **Rationale**: the paths of "Settings file locations" (docs); reading the environment lets the tests point
  `HOME` at a scratch directory and keeps the real user's file out of every test (spec FR-013).
- **Alternatives**: named profiles (`User/profiles/<id>/settings.json`) – their ids are opaque and the active
  profile per workspace lives in VS Code's state database, so a read could not tell which profile the human uses
  here; the runbook asks for the default profile and the check says unknown otherwise (spec edge case). VSCodium
  and other forks – out of scope.

## R2 – Reading JSON with comments in the standard library

- **Decision**: a small scanner removes `//` and `/* */` comments outside strings and a comma whose next
  non-blank character is `}` or `]`, then `json.loads`; the file is read as `utf-8-sig`. Any `OSError`,
  `UnicodeDecodeError` or `ValueError` makes the step unknown with "cannot be read" or "is not valid JSON with
  comments".
- **Rationale**: VS Code's settings files are JSONC (comments and trailing commas are common in hand-edited
  user settings); FR-60 allows the standard library only.
- **Alternatives**: a regex strip – breaks on `//` inside strings (URLs, the allowlist's own regexes); a JSONC
  package – not in the standard library.

## R3 – What makes the step `done`

- **Decision**: the settings object (top level a JSON object) where
  1. `chat.tools.terminal.autoApprove` is an object holding the runbook's marker key `/^git status\b/` with the
     value `true` or an object whose `approve` is `true`;
  2. `chat.tools.terminal.enableAutoApprove` is not `false` (it would turn every saved rule off);
  3. `chat.tools.global.autoApprove` is not `true`;
  4. `chat.defaultConfiguration.approvals` is not `"allowAll"`.
  With two editions, either one `done` is enough; otherwise the first existing file's cause is reported
  (`Code` before `Code - Insiders`).
- **Rationale**: the marker shows the runbook's block was pasted (the exact key string, not any user rule for
  `git status`); 2–4 are the blanket approvals the runbook forbids (clarify B, spec FR-003), which would make the
  allowlist meaningless and remove the only guard under `ChatHooks = false`.
- **Alternatives**: checking every entry of the block – brittle when the human trims or extends it, and the
  block may change between core versions; checking the policy (managed settings) – not in the user's file and not
  readable without VS Code.

## R4 – States and the gate

- **Decision**: `n/a` when the profile's agents lack `copilot` (unchanged) or no settings file exists for any
  edition; `done` as R3; otherwise unknown (`None`) with the cause. Never `todo`, so the gate
  `setup-incomplete` never closes because of `vscode`. The maintainer's marking still wins (rule 1).
- **Rationale**: grilling Q5 – the fact is per human and per machine while the gate is per repository; spec 513
  defines unknown as "never blocks" and af-setup names unknown steps with their reason.
- **Alternatives**: `todo` when the entry is missing – rejected in grilling (would block a second maintainer, a
  Claude-only human with VS Code installed, or CI).

## R5 – The allowlist block (clarify B)

- **Decision**: anchored regex keys, value `true`, to merge into `chat.tools.terminal.autoApprove` of the user
  settings: `git status`, `git diff`, `git log`, `git show`, `git ls-files`, `git merge-base`, `git rev-parse`,
  `git fetch`, `git branch --show-current` (exact), `git worktree list`, `git add`, `git commit` without
  `--no-verify` or `-n` (a negative lookahead; `--amend` and a message holding ` -n` also ask), `git switch`; `gh pr view|checks|list|diff`, `gh issue view|list`, `gh run list|view`. No entry
  for `git push`, `gh pr create`, `gh pr merge`, any `python3`/`python`/`uv` command or Spec Kit script.
- **Rationale**: the docs: keys are prefixes or `/regex/`; each subcommand of a compound command is matched on its
  own, so `git status && git push` still asks for the push; an anchored `^git commit` does not match
  `git -c core.hooksPath=… commit`. User settings apply in every workspace, so an entry that runs repository code
  by file name would run any repository's file of that name (clarify B).
- **Alternatives**: plain prefix keys (`"git status": true`) – a prefix also matches `git statusx`-like
  look-alikes less predictably than an anchored word boundary; `false` entries for push and pull requests – a
  `false` only asks, which is already the default for commands without an entry.

## R6 – Approve when asked

- **Decision**: the runbook lists the commands that ask each time – `python3 scripts/factory_status.py`,
  `python3 scripts/execution_record.py`, the checks of `AGENTS.md` (`python3 scripts/ci/…`, `uv run …`), the Spec
  Kit scripts with their same-command `SPECKIT_PYTHON_EXECUTABLE` prefix (ADR-0104), `git push origin <work
  branch>` and `gh pr create` – with "Allow Once" (never "Always Allow …", which would save a rule in user settings
  for every workspace), and one sentence on why per group: repository code by file name in every workspace (the
  prompt is the only guard with hooks off); a push and a pull request fit ADR-0100 (starting an item approves
  them, the human still sees the prompt; a background worker's prompt waits in the main chat, T-64 T6).
- **Rationale**: clarify B and the ADR-0100 note of the grilling; the menu names come from T-64 T6.

## R7 – Where the step's text lives and how products reach it

- **Decision**: core's `docs/runbooks/vscode-copilot.md` with sections `## Surfaces`, `## 1. Approvals mode`,
  `## 2. The allowlist`, `## 3. Approve when asked`, `## 4. Hooks`, `## 5. Check`. The setup list's runbook
  field is `docs/runbooks/vscode-copilot.md#2-the-allowlist` (the section with the one action; the check section
  follows it). The template's `bootstrap.md` gets step 9 "VS Code with Copilot" after step 8 (no renumbering,
  after the human's first push of #568) and `AGENTS.md` "Setup (once per clone)" a line after its block; both
  name "ai-factory-core `docs/runbooks/vscode-copilot.md`" as the template already names core's runbooks.
- **Rationale**: grilling Q1; the setup list links core's runbooks (ADR-0101); a template copy would go stale.
- **Alternatives**: link `#5-check` (the spec's first wording of FR-006) – the human landing there needs the
  action, which is section 2; the spec's FR-006 now says "the allowlist section".

## R8 – Tests without the real settings

- **Decision**: `scripts/tests/test_factory_status.py` sets `HOME` to a scratch directory and drops
  `XDG_CONFIG_HOME` and `APPDATA` in its module-level `ENV` (every subprocess of the file), and the vscode tests
  write settings files under that home at the path of the running OS. A unit test of the path function covers the
  three OS layouts with given environments. The init test runs the real `factory_init.py --skip-speckit` and
  reads the fresh product's `AGENTS.md`, `docs/tech.md`, `docs/structure.md` and `docs/runbooks/bootstrap.md`; the
  constitution template is read from core (as `CoreSpeckitLayers` does).
- **Rationale**: spec FR-012, FR-013; git in the tests already takes author and committer from the environment,
  so a scratch `HOME` changes nothing else (checked by running the whole file).
- **Alternatives**: a test-only environment variable in the script – a production knob for tests only.
