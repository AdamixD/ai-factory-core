---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0001 Baseline decisions from the design vault

## Context and Problem Statement
AI Factory was designed in a separate Obsidian vault (in Polish) before this
repository existed. Twenty ADRs were recorded there (vault IDs `ADR-0001` to
`ADR-0020`). Once this repository exists, it is the source of truth for decisions
scoped to core and products, and everything here must be in English. Translating
every vault ADR during the bootstrap would delay it without changing any decision.

## Decision Drivers
- one source of truth for core decisions
- English-only repository
- a small bootstrap that can be reviewed in one sitting

## Considered Options
1. Adopt the accepted vault decisions as a baseline, summarised in this ADR; migrate full ADRs later
2. Migrate (translate) every accepted vault ADR during the bootstrap
3. Keep decisions only in the vault and link to them

## Decision Outcome
Chosen option: "1. Adopt as a baseline", because it makes the decisions binding
here immediately and keeps the bootstrap small. Full ADRs are migrated as a
separate task; a migrated ADR gets the next free number in this repository and
names its vault ID in "More Information". Vault IDs below are prefixed `vault:`
so they are never confused with repository ADR numbers.

### Adopted decisions (all accepted 2026-11-28)

| Vault ID | Decision |
|---|---|
| vault:ADR-0002 | Spec Kit is the foundation, without a fork. Core ships a base preset, stack presets, an `ai-factory` extension and per-stack bundles. Spec Kit is pinned exactly (version, hashes, drift test) and upgraded by pull request about monthly. Products receive core through a single channel: a sync pull request from a core tag that installs the bundle from a local path, runs `factory sync`, and updates `.factory/factory.lock`. `specs/` is immutable history; `docs/` is the living state, updated in the same pull request. |
| vault:ADR-0005 | `develop` (integration) and `main` (production). Branches `<type>/<issue>-<slug>`; squash into `develop`; release `develop → main` as a merge commit with a tag; hotfix from `main`, landing in `develop` then `main`; `spike/` never merged. Conventional Commits with the issue number, commitlint, semantic-release on `main`, rulesets, merge queue, CODEOWNERS on managed files. |
| vault:ADR-0006 | Documentation in the control-plane format: MADR 4.0 ADRs in `docs/adr/ADR-NNNN-kebab.md` with an index; one requirements register with FR/NFR tables, MoSCoW, phase, EARS criteria, source and status, IDs never reused. Spine: `product.md`, `tech.md`, `structure.md`, `architecture.md`, `domain-model.md`, `GLOSSARY.md`, `roadmap.md`, `requirements/`, `adr/`, `ux/` (UI products only). |
| vault:ADR-0008 | One set of skills and instructions for Claude Code and GitHub Copilot: authored in core, generated into both tools' formats, validated in CI. |
| vault:ADR-0012 | AI attribution on: `Co-Authored-By` in commits and a footer in pull requests, enforced by commitlint. |
| vault:ADR-0013 | Guardrails are enforced in six layers; a `must` guardrail is an automated CI check. |
| vault:ADR-0014 | Product profile (UI or not); services without UI go through a contract-first stage. |
| vault:ADR-0015 | Browser UI testing in three modes: agent click-through (IDE built-in browser, Playwright MCP fallback), Playwright e2e as a CI gate, and human acceptance. |
| vault:ADR-0016 | Grilling on two levels (product and feature) before specify. |
| vault:ADR-0017 | Product customisation in two layers: managed (from core, prefix `af-`, written only according to `.factory/manifest.json` with hashes; a local change to a managed file becomes a conflict in the sync pull request) and local (`.factory/local/`, never touched by sync). |
| vault:ADR-0018 | Core installs its own process from the current HEAD; recovery procedure `factory sync --from <last tag>`. |
| vault:ADR-0019 | UI skill set: Impeccable as the core, ui-ux-pro-max as an option. |
| vault:ADR-0020 | Product lifecycle: requirements → prototype (React + MSW) → acceptance → derive the domain model and API contract → backend → delivery; services without UI: requirements → contract → build → delivery. |

Not adopted (still `proposed` in the vault, decided later): vault:ADR-0003
(repository structure and plugin marketplace), vault:ADR-0004 (standards format),
vault:ADR-0010 (stack standards), vault:ADR-0011 (dashboard and knowledge graph).
vault:ADR-0001 is vault-only; vault:ADR-0007 and vault:ADR-0009 are superseded.

### Consequences
- Good: decisions apply in this repository from the first commit.
- Good: the bootstrap stays reviewable.
- Bad: the rationale and rejected options stay in Polish in the vault until migration.
- Known gap: on a personal GitHub account, rulesets on private repositories need
  GitHub Pro and merge queue needs an organisation. Until the repository moves to
  an organisation, branch protection from vault:ADR-0005 is a convention backed by
  CI, not an enforced rule.

### Confirmation
`docs/adr/README.md` lists this ADR; `scripts/ci/check_doc_ids.py` validates the
index in CI. The migration task is tracked in the vault roadmap.

## More Information
- Design vault: `AI-Factory/02 ADR/` (local Obsidian vault, Polish).
- Later decisions that replace or refine rows of the table above, without
  rewriting this record (added 2026-12-02, issue #96); read them before the row:

  | Row | Rule in the row | Later decision |
  |---|---|---|
  | vault:ADR-0005 | rulesets, merge queue, CODEOWNERS | ADR-0002: protection by convention and the merge train |
  | vault:ADR-0005 | commitlint, semantic-release on `main` | ADR-0018: check `Commit messages`; semantic-release deferred |
  | vault:ADR-0012 | attribution enforced by commitlint | ADR-0009, superseded by ADR-0018: `Co-Authored-By` by convention, not checked |
  | vault:ADR-0017 | `.factory/manifest.json` with hashes | ADR-0013; manifest deferred to product sync (ADR-0020, ADR-0021) |
  | vault:ADR-0019 | Impeccable as the core of the UI skill set | ADR-0015, superseded by ADR-0037 |

  Every migrated record is listed in `docs/adr/README.md`.
