---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0002 Branch protection by convention and a merge train

## Context and Problem Statement
The branching decision (vault:ADR-0005, summarised in ADR-0001) assumes protected
`main` and `develop` (rulesets, required checks) and a merge queue. This repository
is private on the personal account AdamixD on GitHub Free:

- the API for rulesets and branch protection returns `403 Upgrade to GitHub Pro or
  make this repository public to enable this feature` (checked 2026-11-29);
- merge queue for private repositories requires an organisation on GitHub
  Enterprise Cloud;
- the owner keeps the repository private and does not plan to move it.

Parallel work (several agents now, several developers later) needs a way to keep
`develop` working without a merge queue or server-side protection.

## Decision Drivers
- parallel work without breaking `develop`
- zero cost, no change of account or visibility
- one mechanism for agents (Claude Code, GitHub Copilot) and humans
- no third-party service with access to the code

## Considered Options
1. Protection by convention + merge train (script and skill) + `base-is-current` check + local blocks
2. GitHub Pro: enforced required checks and "branch must be up to date"
3. External merge queue (for example Mergify)
4. Make the repository public or move it to an organisation (Team / Enterprise)

## Decision Outcome
Chosen option: "1", because it serialises merges at no cost, without changing the
account and without a third-party service.

| Element | Decision |
|---|---|
| Branch protection | by convention: changes reach `main` and `develop` only through pull requests, merged only with green CI |
| Merge train | the only merge path: `scripts/merge-pr.sh <pr>` (skill `af-merge`). It refuses unless the base tip is green, updates the branch with the base tip, waits for the check runs of that exact head, re-reads base and head and repeats if either moved, then merges with `--match-head-commit` – squash into `develop`; `--release` for `develop → main` with a merge commit |
| `base-is-current` | CI job that fails a pull request whose **head** does not contain the base tip. It must check out the head: the default merge ref always contains the base tip |
| Agent block | `.claude/settings.json` denies pushes to `main`/`develop`, force pushes, `--no-verify` and `gh pr merge` |
| Human block | versioned `scripts/hooks/pre-push`, enabled with `git config core.hooksPath scripts/hooks`, rejects updates and deletions of `main`/`develop` |
| Safety net | CI runs on every push to `develop` and `main`; a red `develop` stops the train |
| Files appended by every pull request | requirements register and ADR index – proof of concept in F1.10 |

The rest of vault:ADR-0005 (branches, names, commits, merge methods) stays in
force; only its branch-protection part is replaced. If the repository ever moves
to an organisation with Enterprise Cloud, the native merge queue returns through a
new ADR.

### Consequences
- Good: merges are serialised and each lands on a head that passed CI on top of the
  then-current `develop`.
- Good: no cost, no account or visibility change, no external service.
- Good: agents have one predictable merge path (`af-merge`).
- Bad: GitHub cannot block the web merge button or a push that skips the hook
  (`--no-verify`, a clone without the hook); protection relies on discipline.
- Bad: slower than a queue – every pull request waits for full CI after its update.
- Bad: the hook must be enabled once per clone; Copilot's cloud agent does not use
  it (it works on its own `copilot/*` branches through pull requests).
- Bad (found during implementation): the guarantee is weaker than a merge queue's.
  Two trains run at the same time are not locked against each other, and a base
  change in the seconds between the train's last check and the merge is not
  caught. `--match-head-commit` only protects the head. Acceptable for one
  maintainer; revisit with a second developer (option 2 or 4).
- Bad (found during implementation): `base-is-current` runs on pull request events
  only, so its green result goes stale when the base moves; it is a signal for
  humans, and the train re-checks before merging.
- Bad (found during implementation): the agent deny rules match command prefixes, so
  they miss forms such as a bare `git push` while on `develop`; the hook is the
  effective local block for agents as well.
- Risk: conflicts in files that every pull request appends to; a merge queue would
  not solve them either (F1.10).

### Confirmation
- Two parallel pull requests on the same module: the second is updated and tested
  on `develop` with the first before it lands.
- `git push origin develop` from an agent and from a terminal with the hook enabled
  is rejected (`scripts/tests/test_pre_push.sh` in CI).
- A pull request with a stale base has a red `Base is current` check.
- CI runs after a merge into `develop`.

## Pros and Cons of the Options

### 1. Convention + merge train + check + local blocks
- Good: free, works today, one mechanism for agents and humans.
- Bad: no server-side block; residual race described above.

### 2. GitHub Pro
- Good: GitHub enforces required checks and an up-to-date branch.
- Bad: about 4 USD per month; still no merge queue, so updates still need to be
  serialised (the train is still needed).
- Revisit when a second developer joins and discipline is no longer enough.

### 3. External merge queue
- Good: a real queue.
- Bad: a third-party service with access to private code; cost and terms for
  private repositories unknown.

### 4. Public repository or organisation
- Bad: contradicts the owner's requirement (private, not moved).

## More Information
- Migrated from vault:ADR-0021 (accepted 2026-11-29); the "found during
  implementation" consequences were added during issue #1
  (`specs/001-merge-train/research.md`).
- Related: vault:ADR-0005 (branching, in ADR-0001), vault:ADR-0012 (AI attribution).
- Requirements: NFR-03, NFR-04.
- PR #2 itself was merged through the merge train (`scripts/merge-pr.sh 2 --yes`,
  a0ce338); the `gh pr merge` exception planned in `specs/001-merge-train/` was not used.
- Refined by ADR-0042 (proposed 2026-12-02, issue #96): a push may create
  `develop` and `main` on a new remote (bootstrap).
- The F1.10 risk (files appended by every pull request) is resolved by ADR-0003:
  `merge=union` and a local branch update in the merge train for pull requests into `develop`.
