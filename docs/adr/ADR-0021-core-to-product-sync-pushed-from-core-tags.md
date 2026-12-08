---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0005, ADR-0013
---
# ADR-0021 Core-to-product sync – one channel, pushed from core tags

## Context and Problem Statement
ADR-0005 chose one distribution channel: a sync pull request from a core tag that
installs the bundle from a local path, runs `factory sync` and updates
`.factory/factory.lock`. ADR-0013 added the managed / local layers and the
manifest. ADR-0020 deferred the manifest and the product mode of the generator
to product sync (roadmap F2.3).

Vault:ADR-0003 (still proposed) had more: a second channel for skills (Claude Code
plugin marketplace and `.github/skills`), a GitHub Action in core that opens pull
requests in products, and "locked" files protected by CODEOWNERS. Four questions
were open:
- is there one channel or two;
- what starts a sync and with which credentials;
- which core revisions a product may sync from (this sets the requirement for
  release versioning, roadmap F2.6);
- what protects managed files in a product.

Constraints: the pilot has three private product repositories on GitHub Free,
owned by one person's account (ADR-0002: no enforced protection). A pull request
opened with `GITHUB_TOKEN` does not start normal CI: its runs wait in an
approval-required state
([docs](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/triggering-a-workflow),
checked 2026-11-29), and `GITHUB_TOKEN` cannot write to another repository.

## Decision Drivers
- one source of truth and one update path per product (ADR-0005)
- a change in core reaches every product as a reviewable pull request with green
  CI, without manual copying (roadmap F3.6)
- the smallest credentials that do the job
- products stay usable offline and need no tokens for daily work
- no protection that the plan cannot enforce

## Considered Options
Channel:
1. One channel – the sync pull request carries skills too
2. Two channels – sync pull request plus a plugin marketplace for skills

Trigger:
3. Push from core: a workflow in core, on a release tag, opens the pull request
   in each product with a GitHub App installation token
4. Push from core with a fine-grained personal access token
5. Pull: a scheduled workflow in each product looks for a new core tag
6. Local only: the maintainer runs `factory sync` by hand

Source revision:
7. Only a release tag `vX.Y.Z` on `main`
8. A tag or any commit SHA

Protection of managed files:
9. Manifest with hashes + `factory sync --check` in product CI
10. The same plus CODEOWNERS

## Decision Outcome
Chosen options: "1", "3", "7" and "9".

| Element | Decision |
|---|---|
| Channel | one: the sync pull request. Skills reach products as generator output (`.claude/skills/af-*`, later the Copilot target, F2.5). No plugin marketplace and no separate `.github/skills` channel |
| Command | `factory sync` in product mode (F2.3): core checked out at the tag, bundle installed from the local path, generator run, manifest and `factory.lock` written, branch `sync/core-vX.Y.Z`, pull request opened or updated. The same command runs locally, which is also the recovery path (ADR-0014) |
| Trigger | a workflow in core on a release tag (and `workflow_dispatch`) runs the command for every product in a product list kept in core (file name decided in F2.3) |
| Credentials | a GitHub App owned by the maintainer, installed only on the product repositories, with `contents: write` and `pull_requests: write`; short-lived installation tokens scoped to the selected repositories. Its pull requests start product CI normally. Registering the App, its private key and the repository secret are done by the owner, not by an agent |
| Source revision | only an annotated tag `vX.Y.Z` on `main`; `factory.lock` records the tag and the commit SHA. Changes from `develop` are tried on a fixture product in core CI, not in a real product |
| Protection | the manifest with SHA-256 hashes (ADR-0013) and a product CI job running `factory sync --check`, red when a managed `af-*` file was edited by hand. No CODEOWNERS until a plan enforces them |

Requirement for release versioning (F2.6): each release `develop → main` creates
an annotated tag `vX.Y.Z` on `main`; no other artefact is needed by sync.

### Consequences
- Good: one diff per core release in every product, with green CI before review.
- Good: products hold no core credentials; only core holds the App key.
- Good: adding the workflow is a thin layer over the same command developers run
  locally.
- Bad: core's Actions can write to all product repositories; a compromised core
  workflow reaches them. Mitigated by the narrow App permissions and short-lived
  tokens, not removed.
- Bad: every new product must be added to the App installation and to the
  product list.
- Bad: no early access to core changes from `develop` in real products; feedback
  waits for a release.

### Confirmation
- F2.3: a core CI test runs product-mode sync on a fixture product: a repeated
  sync without changes gives an empty diff, a local skill is not touched, a hand
  edit of a managed file fails `--check` (ADR-0013).
- F3.6: one core tag opens a sync pull request in all three pilot products within
  one workflow run, and product CI runs on each without manual approval.

## Pros and Cons of the Options
### 1. One channel
- Good: one version per product to track (ADR-0005).
- Bad: skills update only with a core release.
### 2. Two channels
- Good: native `/plugin` updates in Claude Code.
- Bad: two versions to track; Copilot has no hosted organisation marketplace;
  the same reason ADR-0005 rejected a Spec Kit catalog.
### 3. Push with a GitHub App
- Good: one workflow and one secret; narrow, short-lived tokens; matches F3.6.
- Bad: setup of the App; core holds write access to products.
### 4. Push with a fine-grained token
- Good: simpler setup.
- Bad: long-lived, tied to a personal account, expires and must be rotated by hand.
### 5. Pull from each product
- Good: each product decides when to update.
- Bad: a workflow and a secret in every product; three schedules instead of one event.
### 6. Local only
- Good: no credentials in CI.
- Bad: the pilot goal of an automatic pull request (F3.6) needs manual steps.
### 7. Tag only
- Good: `factory.lock` always names a release; F2.6 needs only a tag.
- Bad: slower feedback from real products.
### 8. Tag or SHA
- Good: fast experiments.
- Bad: products on unreleased core; the lock no longer names a release.
### 9. Manifest + `--check`
- Good: enforced in CI on every plan.
### 10. Plus CODEOWNERS
- Bad: not enforced on GitHub Free private repositories (ADR-0002); one more
  generated file with no effect in a one-person pilot.

## More Information
- Decided by the maintainer on 2026-11-29 (roadmap F0.9) after a grilling round.
- Refines ADR-0005 and ADR-0013; does not supersede them. Replaces vault:ADR-0003
  (repository structure and distribution), which named the marketplace and
  CODEOWNERS.
- Open check before F2.3: `TODO:` confirm that a personal GitHub Free account can
  register a GitHub App ([registering a GitHub App](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/registering-a-github-app)).
- Installation tokens can be limited to selected repositories
  ([docs](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app),
  checked 2026-11-29).
