# Research: `af-orchestrate` for one repository (#510)

## 1. Claude Code permission rules (the allowlist)

Source: https://code.claude.com/docs/en/permissions and https://code.claude.com/docs/en/settings,
read 2026-12-10.

- **Decision**: write allow rules as exact commands (`Bash(npm run lint)`) or as a command followed
  by `:*` when arguments vary (`Bash(git commit:*)`, which equals `Bash(git commit *)`); write the push
  of work branches with a glob inside the word: `Bash(git push origin feat/*)` and
  `Bash(git push -u origin feat/*)`, one pair per branch type that a worker pushes (`feat`, `fix`,
  `chore`, `docs`, `refactor`, `hotfix`).
- **Rationale**: `:*` is recognised only at the end and means "a space, then anything", so
  `git push origin feat/:*` would not match `git push origin feat/510-x`; `*` may stand anywhere and
  matches any text including spaces. Rules are evaluated deny, then ask, then allow; the first match
  wins and specificity does not reorder them, so the existing deny rules still win.
- **Consequence for deny**: the glob in `feat/*` also matches `feat/x:main`, `feat/x develop`,
  `feat/x --force`, `feat/x +feat/y` and `feat/x --no-verify`. The existing deny rules are prefix rules
  (`git push origin develop:*`) and miss these. The `pre-push` hook rejects any update of `main` or
  `develop` whatever the refspec, but only where `core.hooksPath` is set, and it does not stop a force
  push of a work branch. So the deny list keeps every existing rule and gains rules for a refspec
  onto `main` or `develop`, a second refspec naming them, `--force`/`-f`/`+`, and `--no-verify`
  anywhere in a push. This tightens and never loosens: FR-014's "deny rules stay" holds for every
  existing rule.
- **Compound commands**: every subcommand must be allowed (`&&`, `;`, `|`, …); `cd web && npm run
  lint` passes when `cd` into the subdirectory and the command both qualify. Stack commands are
  therefore allowed in the exact form the stack's `smoke:` lists them, run inside `web/` or `api/`.
- **Environment prefixes**: an allow rule matches past only known-safe variables; a stack step with
  an assignment prefix (`OIDC_SMOKE=1 uv run pytest …`) is not allowlisted and stops a worker – it is a
  smoke-only step, not a routine check.
- **Background agents**: the docs do not say whether project allow rules reach subagents or
  background agents, nor what happens on a prompt there. ADR-0100's Context records the observed
  behaviour (a background agent stuck on a prompt stops). The skill says so and makes "a command
  outside the allowlist" a stop point; the pilot T-77 counts the stops.
- **Alternatives**: broad prefixes (`npm run:*`, `uv run:*`, `python3:*`) – rejected in clarify (Q3);
  `ask` rules for gated commands – not needed: a missing allow already prompts, and a deny would block
  the lead too (the lead runs `scripts/merge-pr.sh` after the human's yes).

## 2. Which commands are routine

- **Decision**: the allowlist holds (a) git and gh routine commands (read-only git; `add`, `commit`,
  `switch`, `merge origin/develop`, `worktree list`; read-only gh; push of work branches;
  `gh pr create`); (b) core's checks exactly as `AGENTS.md` "Checks" and "Start every session" name
  them, and the same checks as the product template's `AGENTS.md` names them; (c) each stack's
  routine `smoke:` steps verbatim (React: `npm ci --no-audit --no-fund`, `npm run lint`,
  `npm run typecheck`, `npm test`, `npm run build`, `npm run e2e`; FastAPI: `uv sync --locked`,
  `uv run ruff check --ignore-noqa .`, `uv run ruff format --check .`, `uv run mypy`,
  `uv run lint-imports`, `uv run python -m scripts.check_licenses`, `uv run pytest` and
  `uv run pytest:*`, `uv run python -m scripts.db_checks`, `uv run python -m scripts.gates all`,
  `docker compose -f compose.yaml up -d --wait db idp`).
- **Also allowed**, as reads or local steps the process names: `gh pr list`, `gh pr diff`,
  `gh issue list`, `git branch --show-current`, `python3 scripts/clean_merged.py` without `--yes`
  (it only lists) and `python3 scripts/execution_record.py` (`af-pr` writes the execution record with
  it); the drift test therefore also reads core's `skills/*/SKILL.md` as documentation.
- **Not routine** (no allow rule, so a worker stops): `scripts/merge-pr.sh`, `scripts/release.py`,
  `scripts/next_id.py` (the lead allocates IDs, ADR-0069), `scripts/clean_merged.py --yes`,
  `gh pr merge` (denied), `gh issue create|edit|close|comment`, `gh api`, `gh repo`, `gh secret`,
  `gh workflow run`, `git tag`, `git push` of `main`/`develop` (denied), installs with
  `--with-deps`, `docker build`, image removal.
- **Drift guard** (clarify Q3): `scripts/tests/test_claude_settings.py` fails when an allow rule
  outside git and gh no longer appears verbatim (without its `:*`) in core's `AGENTS.md`, the
  template's `AGENTS.md` or a stack's `smoke:`; when an allow rule is a bare tool prefix; when a
  gated command matches an allow rule; or when an original deny rule is gone. The test implements
  the documented matching (`:*` at the end, `*` anywhere) in a few lines.

## 3. Loading a policy through a skill

- **Decision**: `applies-to: [skill:<name>]`. `policies.py` parses it into `Policy.skill` (the name)
  with `applies_to == ()`; one entry only, no mix with file classes or `always`; the name must match
  the skill-name pattern. `build()` checks that the skill exists in `skills/` (the loader of policies
  does not know the skills) and that the skill's source has no file at the rendered path. Each target
  renders `rules_body(policy)` to `<target skills dir>/<skill>/references/policy-<domain>.md` when the
  profile selects the skill; `Profile.paths()` returns `()` for it, so the existing "no globs → no
  rules file" branch of both targets skips the rules and instructions files without new code.
- **Rationale**: the skill's copy is where the skill and the worker already read their references;
  `--check` compares the file like every generated file; `existing()` already lists every file under
  a target's `af-*` skill directories, so a stale file becomes an orphan. Products keep the full text
  in `.factory/policies.md` (its "Applies" line says "loaded by skill `af-orchestrate`").
- **CI `MUST coverage`**: `check_must_coverage.py`'s `applies()` treats a skill-loaded policy like an
  `always` one (core and the common layer). No `MUST` exists today; the branch keeps a future one
  honest.
- **Alternatives**: the skill reads `policies/…/POLICY.md` in core and `.factory/policies.md` in
  products (two paths, and the index is large); `always` (against ADR-0100); a file class of
  coordination files (no files to scope by).

## 4. Worktrees, brief, report and queue

- **Decision**: `git worktree add --detach .worktrees/<issue>-<slug> develop`; the brief at
  `$(git -C <worktree> rev-parse --git-dir)/af-brief.md`, the last report beside it as
  `af-report.md`; the queue at `$(git rev-parse --git-common-dir)/af-queue.md`.
- **Rationale**: the specify hook refuses an existing branch (`create-feature-branch.sh`), so the
  worktree starts detached and the worker's first step creates the branch from `develop`. A worktree's
  git directory (`.git/worktrees/<name>/`) is private to it, never committed and removed by
  `git worktree remove` (which `scripts/clean_merged.py` runs after a merge), so the brief and report
  go with their item; the common git directory outlives every worktree, so the queue survives a new
  lead session (clarify Q2).
- **Alternatives**: a tool's own isolation (allowed when it gives the same result: a worktree off
  `develop` that the board sees); tracked files (`develop` is protected); the lead's context only
  (lost on compaction).

## 5. Evals

- **Decision**: `skills/af-orchestrate/evals/fixture.py --state <state> <target>` runs the af-factory
  fixture (`p1` or `p1-review`, read-only use of `skills/af-factory/evals/fixture.py`) and adds the
  worktrees, briefs, reports, queue and a `gh` wrapper that answers `pr view` and `pr checks` for the
  fixture's pull request and passes everything else to the af-roadmap stub (whose log records every
  call). States: `worker-ready` (a worktree on the US-02 branch whose pull request is open with green
  checks, its brief), `in-flight-3` (three worktrees with disjoint briefs), `board` (two in flight,
  one report `question`, one queued item).
- **Rationale**: the existing stub supports `pr list` but not `pr view` or `pr checks`, and its file is
  not this item's; a wrapper keeps it untouched.
- **Grading**: the reply, `git worktree list`, the brief and report files, the queue file and the stub's
  `calls.log` (no `pr merge`, no merge-train run).
