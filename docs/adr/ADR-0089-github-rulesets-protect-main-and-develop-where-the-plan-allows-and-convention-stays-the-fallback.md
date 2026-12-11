---
status: accepted
date: 2026-12-10
decision-date: 2026-12-10
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0002
---
# ADR-0089 GitHub rulesets protect `main` and `develop` where the plan allows, and convention stays the fallback

## Context and Problem Statement
ADR-0002 chose branch protection by convention because core was private on GitHub Free, where
the rulesets API answered `403`. Core is now public (ADR-0046), and rulesets are available for
public repositories on every plan. Products may still be private on GitHub Free, where the
convention remains the only option.

The Copilot path has no agent-side block where repository hooks are skipped (ADR-0086,
ADR-0088): nothing local stops an agent's `gh pr merge` or `--no-verify` push. A server-side
rule closes that gap for `main` and `develop`.

A ruleset must not break what already works:
- the merge train (`scripts/merge-pr.sh`): squash into `develop` after a local update of the head
  (ADR-0003); a merge commit for the release `develop → main` whose head may lack `main`'s tip
  when the merge gives `develop`'s tree (ADR-0066, NFR-03); a squash of `hotfix/<N>-<slug>` into
  `main` (ADR-0065);
- product sync: the bot `ai-factory-sync[bot]` pushes `sync/<issue>-core-vX.Y.Z` with
  `--force-with-lease` and opens a pull request into `develop` (ADR-0021, ADR-0064);
- the bootstrap push of a new product, which creates `develop` and `main` (ADR-0042);
- the release: `scripts/release.py publish` pushes only an annotated tag (ADR-0060);
- CI that skips what a change cannot affect (ADR-0061): no workflow has `paths:` under `on:`; a
  skipped job reports its check as passed (an in-job notice) or as skipped (a job-level `if:`),
  and GitHub counts a skipped required check as passing; a required check from a workflow that
  does not start would wait as "Expected" forever.

How are `main` and `develop` protected on the server, in core and in products?

## Decision Drivers
- A server-side block that holds for every agent and human.
- No change to the merge train, product sync, the bootstrap push or the release.
- No bypass actor: the same rules for the maintainer's own merges.
- Products on a plan without rulesets keep working by convention.

## Considered Options
1. Rulesets on `main` and `develop` where the plan allows, applied by a script the
   administrator runs; convention (ADR-0002) as the fallback.
2. Keep protection by convention everywhere.
3. Classic branch protection rules.

## Decision Outcome
Chosen option: "1", because it closes the agent gap on the server where the plan allows and
changes nothing elsewhere.

- **Rules on `develop` and `main`.** Changes only through a pull request (no required
  approvals: one maintainer cannot approve their own pull request); required status checks;
  no force push (non-fast-forward) and no deletion. No "restrict creations", so the bootstrap
  push still creates both branches (ADR-0042).
- **Up to date.** `develop` requires the head to be up to date with the base (strict), which is
  what the train does. `main` does not, because a release head may lack `main`'s tip
  (ADR-0066); the train's `Base is current` keeps that rule.
- **Merge methods.** `develop`: squash only. `main`: merge commit (release) and squash (hotfix).
- **Required checks.** Only checks that report on every pull request into the branch: jobs of
  workflows triggered by `pull_request` without `paths:` under `on:` (ADR-0061 forbids such
  filters; a job skipped by `if:` reports skipped and passes). The script derives the list from
  the workflows and refuses a workflow with `paths:` under `on:`.
- **No bypass list.** The bot only pushes `sync/*` branches and opens pull requests; the release
  pushes only a tag; neither needs a bypass. In an emergency the maintainer disables the ruleset
  for the shortest time, records it in an issue (reason, start and end), and enables it again –
  a step of core's merge-train runbook (`docs/runbooks/merge-train.md`) and of the product
  template's `docs/runbooks/bootstrap.md`.
- **Who applies them.** Not `factory init` (it runs before the remote exists and without admin
  rights). `scripts/setup_rulesets.py`, run by the repository administrator after the bootstrap
  push, creates or updates both rulesets idempotently; its step goes where the product's
  bootstrap push is described (`stacks/common/template/docs/runbooks/bootstrap.md`). On a plan
  without rulesets it says so and exits without an error, and the convention of ADR-0002 applies.
- **Core.** The maintainer applies them to core with the same script (T-67).

### Consequences
- Good: a server-side block on `main` and `develop` for every agent, with or without hooks.
- Good: the merge train, product sync, bootstrap and release work unchanged.
- Bad: two mechanisms (rulesets and convention) depending on the plan; the router and docs must
  say which one a repository has.
- Bad: a new required check must be added to the rulesets by running the script again.
- Bad: GitHub's "up to date" cannot express the release exception, so `main` relies on the train
  for it.

### Confirmation
- Tests of `scripts/setup_rulesets.py` on recorded API answers: the rules above, the derived
  check list, a refusal of `paths:` under `on:`, and the clean exit without rulesets.
- After T-67 in core: a direct push to `develop` with `--no-verify` is refused by GitHub, the next
  merge-train run into `develop` and the next release into `main` merge unchanged.

## Pros and Cons of the Options

### 1. Rulesets where available, convention as fallback
- Good: server-side enforcement; nothing in the process changes.
- Bad: plan-dependent; one more setup step for administrators.

### 2. Convention everywhere
- Good: nothing to set up.
- Bad: nothing stops a Copilot agent without hooks from `gh pr merge` or a `--no-verify` push.

### 3. Classic branch protection
- Good: well known.
- Bad: rulesets supersede it on GitHub; no ruleset-level history or bulk targeting; the same
  plan limits.

## More Information
- Refines ADR-0002 (server-side protection where the plan allows; the convention stays).
- Related: NFR-03, NFR-04, FR-58; ADR-0003, ADR-0021, ADR-0042, ADR-0046, ADR-0060, ADR-0061,
  ADR-0064, ADR-0065, ADR-0066, ADR-0088; roadmap T-67.
- Sources (read 2026-12-10): GitHub rulesets
  https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets.
