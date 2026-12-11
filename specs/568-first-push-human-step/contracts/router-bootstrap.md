# Contract: the router's `bootstrap` step

`python3 scripts/factory_status.py --json [--offline]` in a product:

- `origin` configured, a commit, no `refs/remotes/origin/develop` → `"step": "bootstrap"`,
  `next[0].run` = `docs/runbooks/bootstrap.md`, `next[0].why` begins `no origin/develop` and names the first push
  (runbook step 5) and `git fetch origin` for a clone that never fetched.
- Online the router fetches `origin` with `--prune` first, so the ref reflects the remote; offline it is the last
  fetched state.
- Core is never `bootstrap`.
- The earlier conditions (no commit; no `origin`) keep their order and reasons.
