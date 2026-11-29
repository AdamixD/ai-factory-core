---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0005 Spec Kit as the foundation – core as preset, extension and bundle

## Context and Problem Statement
AI Factory must be built on github/spec-kit (owner's requirement).
- Spec Kit v1.4.5 (2026-11-25) has the primitives integration, extension, preset,
  workflow, bundle and catalog.
- Upstream recommends sharing resources through presets and extensions instead of
  editing installed files.
- Releases ship every 2–4 days with no API stability guarantee.
- Spec Kit describes four models for what happens to specs after merge and imposes
  none.

How does core build on Spec Kit, and how does it reach products?

## Decision Drivers
- Spec Kit as the foundation (requirement)
- upstream upgrades without a fork
- the same process in every product
- one reviewable update path in a product
- changing requirements without rewriting history

## Considered Options
1. Mechanism: base preset + stack presets + `ai-factory` extension + per-stack bundles, no fork
2. Mechanism: fork Spec Kit in core
3. Mechanism: own process without Spec Kit
4. Distribution: private Spec Kit catalog (GitHub Releases) for bundles + a sync pull request for the rest of core
5. Distribution: one channel – a sync pull request that installs the bundle from a local path

## Decision Outcome
Chosen options: "1" and "5".

| Element | Decision |
|---|---|
| Mechanism | core publishes the preset `ai-factory-base`, stack presets, the extension `ai-factory` (commands, hooks) and per-stack bundles with pinned versions; no fork |
| Spec Kit version | exact pin (version + file hashes + drift test in core CI); deliberate upgrade by pull request in core about once a month |
| Distribution to products | sync pull request (below) |
| Distribution in core | the same flow, locally from HEAD (`./speckit/bundles/<stack>`), per ADR-0014 |
| Specs after merge | `specs/<feature>/` is immutable history; the living state is the requirements register and `docs/` (product, architecture, domain model, API), updated in the same pull request |

Sync pull request flow:
1. The workflow checks out core at a tag (`v0.3.0`).
2. It installs the bundle from a local path: `specify bundle install ./core/speckit/bundles/<stack>`.
3. It runs `factory sync` (skills, `AGENTS.md`, rules, CI).
4. It updates `.factory/factory.lock`.
5. It opens the pull request `sync/core-v0.3.0` in the product.

### Consequences
- Good: one core version per product, one update path, one diff to review.
- Good: Spec Kit's hash manifests detect local changes without a catalog server.
- Good: developers need no catalog tokens; the repository works offline.
- Good: a requirement change does not rewrite old specs.
- Bad: the drift test and the sync workflow must be maintained.
- Bad: Claude and Copilot in one repository need `--force` at init (ADR-0008).
- Bad: extensions provide no always-on instructions (spec-kit#4200), so rules are
  injected by the generator.
- Bad: with "specs are history", every pull request must update `docs/` (checked
  in spec review).

### Confirmation
- PoC: a sync pull request on a fixture product from a core tag gives the full set
  of templates, commands and skills; a repeated sync without changes gives an
  empty diff; a locally changed managed file is detected.
- Drift test in core CI.

## Pros and Cons of the Options

### 1. Preset + extension + bundle
- Good: follows upstream's direction; layers with priorities.
- Bad: bundles have no rollback (mitigated by the pull request – a bad result
  never reaches the base branch).

### 2. Fork
- Good: full control.
- Bad: constant rebasing on releases every 2–4 days.

### 3. Without Spec Kit
- Bad: contradicts the requirement.

### 4. Catalog + sync pull request (first recommendation, withdrawn)
- Good: native `specify bundle update`.
- Bad: the catalog ships only Spec Kit files; the rest of core still needs a sync
  pull request – two channels and two versions to track.
- Bad: the bundle install and the generator write to the same folders.
- Bad: catalog tokens for every developer and CI.
- A catalog can be added later without changing the bundle format, once teams
  outside the sync process use core.

### 5. Sync pull request
- Good and bad: as in Consequences.

## More Information
- Migrated from vault:ADR-0002 (accepted 2026-11-28, four separate decisions;
  summarised in ADR-0001). During the decision the distribution recommendation
  changed from a private catalog to the single sync channel (option 4).
- Related: ADR-0013 (managed and local layers), ADR-0014 (core installs from HEAD);
  vault:ADR-0003 (repository structure and distribution, still proposed).
- Requirements: NFR-01.
