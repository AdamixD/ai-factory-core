# Research: the bootstrap's first push is the human's step (#568)

## R1 – What refuses the agent's push today

- Decision: only Claude Code's `permissions.deny` in `.claude/settings.json` (`Bash(git push * develop*)`,
  `Bash(git push * main*)`, and the narrower `Bash(git push origin develop)` forms) refuses
  `git push -u origin develop main`; it stays unchanged (spec FR-010).
- Rationale: `scripts/hooks/agent_guard.py` already lets a push create `develop`/`main` on a configured remote that
  lacks them (spec 464, review finding R4-1, `docs/tech.md` guard row); `pre-push` allows the same creation
  (ADR-0042). The issue's claim that the guard denies it is stale; the pull request says so.
- Alternatives considered: a narrow allow rule for the creation (rejected by the grilling: no allow path for the
  agent; a permission rule cannot tell creation from update anyway).

## R2 – How the human runs the command

- Decision: `! git -C <target> push -u origin develop main` in the Claude Code prompt, or the same command without
  `!` in the human's own terminal.
- Rationale: a `!` command is run by the human's shell, not through the agent's Bash tool, so neither the deny list
  nor the agent hooks apply; `-C <target>` because the new-product entry runs in a core session whose working
  directory is core (the resume entry runs in the product, where `-C .` is the same command). The pattern matches
  GR-CHAT-006's secrets (`! gh secret set …`).
- Alternatives considered: `cd <target> && git push …` (two commands in one line; `-C` is one).

## R3 – The wizard's check

- Decision: `git -C <target> ls-remote --heads origin develop main` – both `refs/heads/develop` and
  `refs/heads/main` in the answer → `git -C <target> fetch origin` and go on with steps 6–7; otherwise name the
  missing branch and offer retry or "skip for now".
- Rationale: reads the remote itself (ADR-0101: the wizard checks every step, never trusts the chat); works with the
  eval fixture's bare repository, no `gh` stub needed; the fetch writes the remote-tracking branches the router
  reads (R4).
- Alternatives considered: `gh api repos/<repo>/branches` (needs the stub to answer it; a second source of truth).

## R4 – The router's `bootstrap` step

- Decision: `compute_step` (`scripts/factory_status.py`) also reports `bootstrap` for a product that has a commit
  and `origin` but no remote-tracking `origin/develop`, reason "no origin/develop: the first push (runbook step 5)
  …". It reads the ref locally (`git rev-parse --verify --quiet refs/remotes/origin/develop`), kept in the
  `BranchContext`, so the JSON state gains no field.
- Rationale: without it a skipped push is lost (the router would report the work's own step). The router fetches
  `origin` with `--prune` before it reads (unless `--offline`), so the ref is current online; offline it is the last
  fetched state. A push with `-u` writes the ref in the pushing clone; any fresh clone has it.
- Only `origin/develop`, not `origin/main` (coordinator, 2026-12-11, narrowing grilling Q4): a single-branch
  clone has no `origin/main` and would be reported `bootstrap` falsely; the eval fixtures of af-roadmap, af-factory,
  af-setup and af-orchestrate give `origin` only `develop`; a partial push (develop without main) is caught by the
  wizard's own check of both branches (R3). Prototype: checking `develop` only changes 3 tests of
  `test_factory_status.py`; checking both changes 4 plus those fixtures.
- Alternatives considered: both branches (above); the upstream configuration `branch.develop.remote` (absent in
  clones that never ran `-u`).

## R5 – Test fixtures

- Decision: `scripts/tests/test_factory_status.py`'s `Base.commit()` moves `refs/remotes/origin/develop` to `HEAD`
  when it commits on `develop` (as a merged pull request would), so its product fixtures stand for a bootstrapped
  product; the three tests that need a missing remote base delete the ref; new tests cover the new `bootstrap`
  reason and core's exemption.
- Rationale: the fixture's `origin` was "bootstrapped (never fetched)"; keeping `origin/develop` equal to
  `develop` keeps every merge-base and ahead/behind result the same as before (the router falls back from
  `origin/develop` to `develop`).
- CI `Init smoke` already pushes with `-u` before asserting "not `bootstrap`"; it gains one assertion: after
  `git remote add` and before the push, the step is still `bootstrap`.

## R6 – Evals of af-setup

- Decision: `pl-new-product-full` adds no scripted push; after its bootstrap yes the agent gives the push command,
  the scripted "Zrobione." comes without a push, and the expectations require the failed check (an `ls-remote`
  that finds neither branch), no `repo edit` and no `workflow run` in `calls.log`, no agent `git push` of
  `develop`/`main`. `pl-new-product-public-jira` keeps its policy step; its last reply gives the push command and no
  agent push happens.
- Rationale: the fixture cannot run the human's command; the failed check is the behaviour the fix adds.

## R7 – Where the steps are described

`skills/af-setup/references/steps.md` (Bootstrap table, row 5, the one yes, resume), `skills/af-setup/SKILL.md`
(new-product step 5, "Approval and workers", Gotchas), the generated copies `.claude/skills/af-setup/` and
`.github/skills/af-setup/` (`uv run generator/factory_sync.py`), `stacks/common/template/docs/runbooks/bootstrap.md`
(intro and step 5), `docs/tech.md` (factory init step 5, the guard row), `scripts/factory_status.py` and its tests,
`skills/af-setup/evals/evals.json`, `.github/workflows/ci.yml` (Init smoke). `docs/structure.md` names no step:
unchanged. `policies/setup` (GR-SET-002) already covers a human step: unchanged.
