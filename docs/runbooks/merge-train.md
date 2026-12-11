# Runbook – the merge train

`scripts/merge-pr.sh` (skill `af-merge`, ADR-0002) merges a pull request only when the base tip
and the head are green. One exception: in a product, a red `develop` still takes an exempt sync
pull request with a green head and `Core sync` from the base, because only that pull request can
fix a `develop` that core made red (#393, ADR-0077; `docs/runbooks/product-sync.md` section 4).
This runbook says what green means and how to clear a stuck check.

## What counts as green (spec 227)
- Only check runs of GitHub Actions workflow runs triggered by `push`, `pull_request` or
  `pull_request_target` count. A manual `workflow_dispatch` (for example a dry run of
  `product-sync.yml` on `develop`), a `schedule` or a `release` run on the same commit does not.
- One exception, for the base tip only (#320, spec 327): a commit that has no `push`,
  `pull_request` or `pull_request_target` run at all counts its `workflow_dispatch` runs. That
  is the init commit of a new product, whose first push starts no workflow; step 7 of its
  bootstrap runbook dispatches them. The head of a pull request never counts dispatched runs.
- Of the runs of one check – same app, workflow file, event and name – only the newest counts.
  A failed run superseded by a rerun of the job, or by a newer run of the same workflow and
  event (an edited description re-runs `review.yml`, ADR-0041), no longer blocks; an empty
  commit or deleting the run is not needed.
- A check of the same name from another workflow, event or app is another check and counts.
- Green: every counted check completed with `success`, `skipped` or `neutral`. A pending one
  makes the train wait (`MERGE_PR_TIMEOUT_SECONDS`, default 1800 s, then exit 4).

## A job stuck `in_progress`
Seen 2026-12-07: a workflow run was `completed`, but one of its jobs stayed `in_progress`, so
the train waited until its timeout. Rerun that job (Actions → the run → the job → Re-run job,
or `gh run rerun <run-id> --job <job-id>`); its new check run is the newest and counts. Then run
the train again.

## A failed check that should not count
- An older run of the same check: rerun the job or let the newer event finish; the newest run counts.
- Re-running an old `pull_request` run replays its old payload (an old description), so for
  `Review record` edit the description instead: that starts a new run.

## Rulesets
Where the plan offers rulesets, GitHub itself refuses what the train must not do (ADR-0089): two rulesets,
`ai-factory: develop` and `ai-factory: main`, active and without a bypass actor, refuse deletion and force
pushes, accept changes only through a pull request (no required approvals; `develop` squash only, `main` merge
commit and squash) and require the checks that report on every pull request into the branch. `develop` requires
the head to be up to date with the base; `main` does not, because a release head may lack `main`'s tip
(ADR-0066; a release branch contains it, ADR-0111) – the train's `Base is current` keeps that rule. The train, product sync, the bootstrap push and the
release work unchanged. On a plan without rulesets (a private repository on GitHub Free) the convention of
ADR-0002 applies.

**Apply or refresh** – the repository administrator, in the repository root on an up-to-date `develop`, after the
bootstrap push and again whenever a workflow adds, renames or removes a job (a new required check is not picked
up otherwise):
```bash
uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py --dry-run   # read only: the checks and the plan
uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py
```
The script derives the required checks from `.github/workflows/` and refuses a workflow with `paths:` or
`paths-ignore:` under `on:` (ADR-0061) or a job whose check name is only known at run time; it changes nothing
when the rulesets already match. Check: a second run prints both rulesets `unchanged`, and
`python3 scripts/factory_status.py` reads the setup step `rulesets` as `done`. Agents prepare the command and run
only `--dry-run`; applying it is the administrator's step.

**Emergency** – when something only a direct push or a merge outside the train can fix (there is no bypass
actor), for the shortest time:
1. Open an issue (type Task) with the reason and the start time.
2. Disable the ruleset of the branch concerned (both without a branch):
   ```bash
   uv run --no-project --with pyyaml==6.0.4 python scripts/setup_rulesets.py --disable develop
   ```
3. Do the one thing the issue names; nothing else.
4. Enable again with a plain run (above), check that it prints `unchanged` on a second run, and close the issue
   with the end time.
