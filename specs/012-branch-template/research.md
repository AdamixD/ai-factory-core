# Research: work branches and spec directories named after the GitHub issue

Source read: Spec Kit at the pin (`v1.4.5`, `6ba8bee`), `extensions/git/`
(extension `git` 1.0.9), `templates/commands/specify.md`,
`scripts/bash/common.sh`. Experiments ran in throwaway clones of this repository
with `uvx --from git+https://github.com/github/spec-kit.git@6ba8beef… specify …`;
nothing was pushed.

## R1 What the `git` extension offers

- Bundled with the CLI, installed with `specify extension add git` (or
  `specify init --extension git`); this repository was initialised without it.
- `before_specify` hook (mandatory) runs `speckit.git.feature`, which calls
  `create-new-feature-branch.sh`. Config: `.specify/extensions/git/git-config.yml`.
- `branch_template` tokens: `{author}`, `{app}`, `{number}`, `{slug}` only. The
  final path segment must start with `{number}-`. There is no `{type}` token and no
  way to pass one.
- `branch_prefix`: a fixed namespace, expands to `<prefix>/{number}-{slug}`.
- `{number}`: next sequential number after the highest in `specs/` and in branch
  names whose last segment matches `^[0-9]{3,}-`, or a timestamp; `--number N` sets
  it but is always zero-padded to 3 digits, and the command template tells the agent
  **not** to pass `--number`.
- `GIT_BRANCH_NAME`: an exact branch name, bypassing the template and numbering.
- The hook creates the branch from the current `HEAD`; it does not choose a base.
- It also registers 17 optional `before_*`/`after_*` auto-commit hooks and the
  commands `speckit.git.{validate,remote,initialize,commit}`.

Evidence (dry runs in a clone with `specs/001-…` and `specs/004-…`, branches
`chore/1-…`, `chore/4-…`):

| `branch_template` | default | `--number 12` |
|---|---|---|
| `{type}/{number}-{slug}` | `{type}/005-branch-template` | `{type}/012-branch-template` |
| `chore/{number}-{slug}` | `chore/005-branch-template` | `chore/012-branch-template` |
| `{number}-{slug}` | `005-branch-template` | `012-branch-template` |
| `GIT_BRANCH_NAME=chore/12-branch-template` | `chore/12-branch-template`, `FEATURE_NUM` `12` | – |

`{type}` stays literal; the default number is 5 (after `specs/004`), not the issue.
The existing branches `chore/1-…` and `chore/4-…` are ignored by its numbering
(fewer than 3 digits).

## R2 How specify names the spec directory

`templates/commands/specify.md` step 3: the spec directory is independent of the
branch. It is `SPECIFY_FEATURE_DIRECTORY` if "explicitly provided" (environment,
argument or configuration), otherwise `specs/<next sequential NNN>-<short-name>`
(`feature_numbering` in `init-options.json`: `sequential` or `timestamp`). The hook's
`BRANCH_NAME`/`FEATURE_NUM` are "for reference" only. Specify then writes
`.specify/feature.json`; later commands resolve the feature from
`SPECIFY_FEATURE_DIRECTORY` or `feature.json` (`common.sh`), never from the branch
name, and do not validate the branch name. So even with the `git` extension, the
spec directory needs `SPECIFY_FEATURE_DIRECTORY` to carry the issue number.

## R3 A core-owned extension through supported primitives

PoC extension `ai-factory` 0.1.0 (one command `speckit.ai-factory.feature`, one
mandatory `before_specify` hook, one bash script), installed with
`specify extension add --dev <dir>`:

- Spec Kit accepted the manifest (`schema_version 1.0`, command name pattern
  `speckit.<ext>.<cmd>`), generated `.claude/skills/speckit-ai-factory-feature/SKILL.md`,
  registered the hook in `.specify/extensions.yml`, and recorded the extension in
  `.specify/extensions/.registry` (`installed_at` timestamp, `source: local`).
- It copied the extension to `.specify/extensions/ai-factory/` (plus
  `.specify-dev/agent-commands/…`, a copy of the generated skill). The integration
  manifests in `.specify/integrations/` were not changed, so the drift test passed
  (`--offline`: `[ok] version`, `[ok] integrity`).
- Script dry run for `--type chore --issue '#12' --short-name "Spec Kit Branch Template"`:
  `{"BRANCH_NAME":"chore/12-spec-kit-branch-template","FEATURE_NUM":"012","SPECIFY_FEATURE_DIRECTORY":"specs/012-spec-kit-branch-template","BASE":"develop",…}`.
- Refusals (exit 1): issue 4 (`specs/004-parallel-doc-appends` exists), type `nope`,
  issue `0`, an existing branch. `hotfix` branched from `main`.
- This feature's own branch was created with the PoC script:
  `chore/12-branch-template`, spec directory `specs/012-branch-template`.

## R4 Drift-test coverage

Today the drift test covers files listed in `.specify/integrations/*.manifest.json`
plus `.specify/workflows/**` and `.specify/templates/*`. Files installed by any
extension (`.specify/extensions/**`, `.specify/extensions.yml`, the extension's
generated skills) are not checked at all. Whatever option is chosen, those files
need a check: for (a) against a fresh install with `--extension git`; for (b) a
fresh install of the pin followed by `specify extension add --dev` of the core
source must reproduce them, and the installed copy must equal the source.

## R5 Comparison

| | (a) `git` extension + template | (b) core extension `ai-factory` | (c) manual |
|---|---|---|---|
| `<type>/` in the branch | no token; only via `GIT_BRANCH_NAME` typed by hand | from `--type`, validated | by hand |
| number = issue | only via `--number` (padded `012`, discouraged) or `GIT_BRANCH_NAME` | from `--issue`, validated | by hand |
| spec dir = issue | no (needs `SPECIFY_FEATURE_DIRECTORY` by hand) | yes, printed for specify | by hand |
| base branch | current `HEAD` | `develop`, `hotfix` → `main` | by hand |
| failure mode | an agent that forgets the override gets `005-…` silently | refuses and stops | forgotten steps |
| extra surface | 5 commands, 17 hooks | 1 command, 1 hook, 1 script | none |
| fork / drift | none; drift check extended | none; drift check extended | none |
| future (F1.6) | – | seed of the planned `ai-factory` extension | – |

## R6 Decision

See ADR-0004. Questions asked in the session on 2026-11-29 (recommendation first)
and the maintainer's answers:

| Question | Answer |
|---|---|
| Mechanism: (b) core extension, (a) `git` extension, (c) manual | (b) core extension |
| Issue number in the branch: `chore/12-slug` or `chore/012-slug` | `chore/12-slug` (not padded) |
| Source: `speckit/extensions/ai-factory/` (seed of F1.6) or a separate `af-branch` | `speckit/extensions/ai-factory/` |
| ADR-0004 status | `accepted` |
