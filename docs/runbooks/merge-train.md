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
