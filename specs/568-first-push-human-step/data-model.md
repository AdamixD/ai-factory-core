# Data model: the router's `bootstrap` step

No stored data changes. The router's step `bootstrap` (`scripts/factory_status.py`, `compute_step`) gains a third
condition; its JSON shape (`step`, `next[0].run`, `next[0].why`) is unchanged.

| Condition (a product, `profile.kind` = `product`) | `step` | `next[0].run` | `next[0].why` starts with |
|---|---|---|---|
| no commit (`branch.head` is `null`) | `bootstrap` | `docs/runbooks/bootstrap.md` | `no commit yet` |
| a commit, no remote `origin` | `bootstrap` | `docs/runbooks/bootstrap.md` | `no remote origin` |
| a commit and `origin`, no ref `refs/remotes/origin/develop` (new) | `bootstrap` | `docs/runbooks/bootstrap.md` | `no origin/develop` |
| all three present | the work's own step | – | – |

Core (`profile.kind` = `core`) is never `bootstrap`.

`BranchContext` (not serialized) gains `unpushed: bool` – the product has `origin` but no
`refs/remotes/origin/develop` – set in `read_branch()`.

## Wizard step 5 states

`todo` (asked) → `done` (check found both branches; fetched) → steps 6–7 run.
`todo` → `missing` (human said done, check found a branch missing) → retry (`todo`) or skip.
`todo` → `skipped` (bootstrap ends; the router keeps `bootstrap` while `origin/develop` is missing).
