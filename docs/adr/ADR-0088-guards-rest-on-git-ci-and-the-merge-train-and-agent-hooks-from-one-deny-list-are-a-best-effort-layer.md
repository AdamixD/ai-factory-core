---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0002
---
# ADR-0088 Guards rest on git, CI and the merge train, and agent hooks from one deny list are a best-effort layer

## Context and Problem Statement
ADR-0002 protects `main` and `develop` with layers: the merge train (`scripts/merge-pr.sh`,
`af-merge`), CI (`Base is current`, `Through a pull request`), the versioned
`scripts/hooks/pre-push` (refuses every update and deletion of `main` and `develop`, force
pushes included, and creation only on a new remote, ADR-0042), and an agent block:
`permissions.deny` in `.claude/settings.json` (pushes to `main`/`develop`, `--force`, `-f`,
`--force-with-lease`, `--no-verify`, `gh pr merge`). ADR-0002 already found that the deny rules
match command prefixes and miss forms such as a bare `git push` on `develop`.

GitHub Copilot does not read `permissions.deny`. Its agent-side equivalent is a `preToolUse`
hook (`.github/hooks/*.json`, `permissionDecision: "deny"`) or managed settings of the
enterprise. On the maintainer's Copilot Business organisation repository and custom-agent hooks
are skipped (`ChatHooks = false`, ADR-0086); user hooks and hooks of plugins loaded from a folder
still run.

A git hook sees only the refs and SHAs of a push, not its flags: it cannot tell `--force` from
`--force-with-lease`. `--force-with-lease` is used only by product sync (`product-sync.yml`,
`docs/runbooks/product-sync.md`); `scripts/update-pr-branch.sh` and the merge train do not force
push.

Which guards hold in both tools, and what is left when the agent cannot be stopped by a hook?

## Decision Drivers
- The same protection of `main` and `develop` in both tools (FR-58, NFR-03).
- Guarantees from layers an agent cannot switch off; agent-side blocks only add to them.
- One deny list, not one per tool.
- No fragile mechanisms in a hook shipped to every product (macOS, Linux, Git Bash on Windows).
- No workaround of an organisation's policy without its administrator's agreement.

## Considered Options
1. Agent-independent layers as the guarantee (`pre-push`, CI, the merge train, rulesets where
   available, ADR-0089); one deny list read by an `agent_guard.py` hook in both tools as a
   best-effort layer.
2. Option 1 plus detection of a bare `--force` in `pre-push` from the command line of the
   parent `git push` process.
3. AI Factory hooks delivered as user hooks or as a Copilot plugin loaded from a folder,
   installed by a setup step, so they run despite `ChatHooks = false`.

## Decision Outcome
Chosen option: "1", because it gives the same guarantee in both tools from layers no agent
setting can switch off, without a fragile hook or a policy workaround.

- **Guarantee (both tools).** `pre-push` keeps refusing every update and deletion of `main` and
  `develop`, force pushes included; CI and the merge train stay the only merge path (ADR-0002);
  the rulesets of ADR-0089 add the server-side block where the plan has them.
- **One deny list.** `scripts/hooks/agent_guard.py` reads one list of denied commands (a data
  file beside it; US-44 names it): pushes to or deletions of `main`/`develop`, `--force`, `-f`,
  `--force-with-lease` and `+<refspec>` pushes, `--no-verify`, overriding `core.hooksPath`, and
  `gh pr merge`. It matches the parsed command, not a prefix.
- **Wiring.** Claude Code: a `PreToolUse` hook on `Bash`; `permissions.deny` in
  `.claude/settings.json` stays as a second layer, and a test keeps it in step with the list.
  Copilot: the Copilot target writes a `preToolUse` hook (`.github/hooks/af-guard.json`) that
  returns `permissionDecision: "deny"`; it runs where the organisation allows repository hooks
  and is skipped otherwise.
- **No flag detection in `pre-push`.** A bare `--force` on a work branch is not detected by git.
- **Residual risk (accepted).** In Copilot without hooks, an agent can force push a work branch,
  push with `--no-verify`, or run `gh pr merge`. The limits: CI runs again on every new head and
  the merge train merges only a head whose checks passed on the current base; the rulesets refuse
  force pushes and direct pushes to `main`/`develop` and require the checks for a merge; where no
  ruleset exists, `Through a pull request` reports a direct push after the fact.
- **User hooks or a folder plugin.** Considered, not adopted: it returns through a new ADR only
  after the organisation's administrator confirms that it fits the intent of the policy that
  skips repository hooks.

### Consequences
- Good: `main` and `develop` are protected the same way in both tools.
- Good: one list of denied commands; the parsed match also catches forms the prefix rules miss.
- Bad: in an organisation without repository hooks, Copilot has no agent-side block; the
  residual risk above is real on work branches.
- Bad: two Claude layers (hook and `permissions.deny`) to keep in step, checked by a test.

### Confirmation
- `scripts/tests/test_pre_push.sh` (unchanged behaviour) and tests of `agent_guard.py` over the
  list, for both output formats.
- A test that `permissions.deny` in `.claude/settings.json` covers the list.
- T-64 (T6) checks a `preToolUse` decision in VS Code where hooks run; the pilot T-69 records any
  guard gap met in Copilot.

## Pros and Cons of the Options

### 1. Agent-independent guarantee, hooks as best effort
- Good: holds in both tools; one list; no fragile code.
- Bad: residual risk in Copilot without hooks.

### 2. Flag detection through the parent process
- Good: would also stop a bare `--force` on a work branch.
- Bad: depends on `ps` and the process tree on each platform; must fail open; a wrong guess
  blocks product sync's `--force-with-lease`.

### 3. User hooks or a folder plugin
- Good: agent-side blocks would run in Copilot despite `ChatHooks = false`.
- Bad: works around an organisation's policy unless its administrator agrees; a setup step per
  machine outside the repository.

## More Information
- Refines ADR-0002 (the agent block in both tools; its residual risk).
- Related: FR-58, NFR-03; ADR-0042, ADR-0086, ADR-0087, ADR-0089; roadmap US-44, T-64, T-69.
- Sources (read 2026-12-10): GitHub hooks configuration
  https://docs.github.com/en/copilot/reference/hooks-configuration, VS Code hooks
  https://code.visualstudio.com/docs/agent-customization/hooks, git hooks (`pre-push`)
  https://git-scm.com/docs/githooks.
