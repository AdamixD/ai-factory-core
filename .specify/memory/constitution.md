<!--
Sync Impact Report
- Version: 1.4.0 → 1.4.1 (PATCH: "Branching and Delivery" says how a hotfix lands: a
  `fix/` branch (the hotfix plus a merge of `develop`) into `develop` first, then the
  hotfix branch into `main` through the merge train's `--hotfix`; ADR-0006, ADR-0065, #203)
- Modified sections: Branching and Delivery (no principle changes)
- Templates requiring updates: none (Spec Kit templates unchanged)
- Earlier: 1.3.0 → 1.4.0 (MINOR: principle VI says where the check of a `MUST` rule
  lives and how it cites the rule, what blocks a merge and what "advisory" means for
  review; ADR-0016, ADR-0058, issue #167)
- Modified principles: VI (a `MUST` check lives in each layer where the rule applies and
  is named with the rule ID; CI `MUST coverage`; a deterministic check blocks the merge;
  review is never the guarantee, cites the rule and weighs a violated `MUST` as P0)
- Templates requiring updates: none – the product constitution template
  (`speckit/presets/ai-factory-base/templates/constitution-template.md`, principle VII)
  was checked: a product receives its checks from core's managed layer and already
  states that a `must` rule is enforced by a CI check; the review meaning reaches
  products through the review skills (US-06, #185); Spec Kit templates unchanged
- Resolved follow-up: "rules format and contracts directory (decision F0.6) will amend
  Principle VI" – the rules format is ADR-0016 (this amendment); the contracts part is
  principle VI "One API Canon" of the product constitution template
- Earlier: 1.2.0 → 1.3.0 (MINOR: the lean exception of principle I also covers the
  root `CHANGELOG.md`, so the release-prep pull request takes the lean path; ADR-0060,
  NFR-10)
- Modified principles: I (lean path: only `docs/` or the root `CHANGELOG.md`)
- Templates requiring updates: none (the product constitution template defines a
  product's own lean path; Spec Kit templates unchanged); `AGENTS.md` updated
- Earlier: 1.1.0 → 1.2.0 (MINOR: data in another language in principle VIII)
- Modified principles: VIII (what the repository writes is in English; UI
  translations, verbatim quotes and source material keep their language;
  ADR-0023, ADR-0036, ADR-0037)
- Templates requiring updates: product constitution template
  (`speckit/presets/ai-factory-base/templates/constitution-template.md`, principle VIII;
  preset and bundle 0.1.1)
- Earlier: 1.0.0 → 1.1.0 (MINOR: lean exception in principle I, ADR-0019)
- Templates requiring updates: none (Spec Kit templates unchanged)
- Earlier: 0.0.0 → 1.0.0 initial ratification (principles I–VIII)
-->
# AI Factory Core Constitution

## Core Principles

### I. Spec-Driven, Built With Itself
Every change to ai-factory-core goes through the same Spec Kit process that core
ships to product repositories (dogfooding). Core installs its own process from the
current HEAD; when HEAD is broken, recovery uses the last release tag
(`docs/runbooks/self-install-recovery.md`). The full path runs every step
(specify, clarify, plan, tasks, analyze, implement) and adds a spec directory with
`spec.md`, `plan.md` and `tasks.md`. A pull request that changes only `docs/`
(decisions, requirements, documentation fixes) or the root `CHANGELOG.md` (the
release-prep pull request) takes the lean path: issue, branch and pull request,
with the pull request description as its record (ADR-0019, ADR-0060). CI check
`Spec artefacts` enforces the boundary. The initial
bootstrap commit was the only other exception.

### II. Specs Are History, `docs/` Is the Living State
`specs/<feature>/` is an immutable record of how a change was decided and built.
The current truth lives in `docs/` (product, tech, structure, architecture,
domain model, requirements, ADR) and MUST be updated in the same pull request
as the change it describes. A pull request that changes behaviour without
updating `docs/` is incomplete.

### III. Stable Identifiers
Requirements (`FR-NN`, `NFR-NN`) and decisions (`ADR-NNNN`) have IDs that are
never reused. A changed requirement gets a new row and the old one becomes
`deprecated (→ FR-NN)`. Specs, commits and pull requests cite IDs instead of
paraphrasing content. CI rejects duplicate or unknown IDs.

### IV. No Fork of Spec Kit
Core extends Spec Kit only through its supported primitives (presets, extensions,
bundles, workflows). The Spec Kit version is pinned exactly (version, commit SHA,
file hashes) in `.factory/speckit.lock.json`; files installed by Spec Kit are
never edited by hand, and a CI drift test enforces it. Upgrades are deliberate
pull requests.

### V. One Source, Two Agents
Skills, agents and instructions are authored once in core and generated for both
Claude Code and GitHub Copilot. Neither tool's format is edited directly in
generated locations.

### VI. Guardrails Are Checks
A guardrail rule (`GR-<DOM>-NNN` in `policies/`) at level `MUST` is guaranteed by a
deterministic check that lives in each layer where the rule applies – core, the
common layer every product receives, or the stack package – and is named with the
rule ID: a CI step or a test that verifies the effective tool configuration or the
behaviour. A comment with the ID is not a check. CI `MUST coverage` fails on a
`MUST` rule without such a check, and a failing check blocks the merge. A rule that
cannot be checked is guidance (`SHOULD`) and is labelled as such. Review is never
the guarantee of a `MUST`: a finding that matches a rule cites its ID, a violated
`MUST` is P0 and blocks until it is fixed or the maintainer overrides it with a
reason – this is what "advisory" means (ADR-0016, ADR-0041, ADR-0058). Products
consume core's files as a managed layer (prefix `af-`, tracked by hashes) and
customise only in their local layer (`.factory/local/`), which core never
overwrites.

### VII. Decisions Are Recorded
Architecturally significant decisions are ADRs (MADR 4.0) in `docs/adr/`. A new
ADR starts as `proposed`; only the owner changes its status. Old ADRs are not
rewritten – they are superseded.

### VIII. English, Attributed, Reviewable
Everything this repository writes (code, docs, skills, commits) is in English.
Content that is data in another language keeps its language: translations of the
user interface, verbatim quotes of people (such as the maintainer's override
reasons) and material that stands for a source in another language (ADR-0023,
ADR-0036, ADR-0037).
Commits follow Conventional Commits with the issue number in the subject; changes
made with an AI agent carry `Co-Authored-By` and the pull request footer.
All changes reach `develop` and `main` through pull requests.

## Branching and Delivery
`develop` is the integration branch and `main` is production. Work branches are
`<type>/<issue>-<slug>` (`feat`, `fix`, `chore`, `docs`, `refactor`, `spike`,
`hotfix`, `sync`), squash-merged into `develop`. Releases merge `develop` into
`main` with a merge commit and a tag. Hotfixes branch from `main`; a `fix/`
branch (the hotfix plus a merge of `develop`) lands the change in `develop` first,
then the hotfix branch lands in `main` through the merge train's `--hotfix`
(core ADR-0065). `spike/` branches are never merged; only their
decision (ADR or requirement) is.

## Quality Gates
A pull request is mergeable when: CI is green (Spec Kit drift, document ID
checks, and the checks added by later features), `docs/` reflects the change,
and the review covers standards, spec conformance and – for UI – the UI review.

## Governance
This constitution overrides other practices in this repository. Amendments are
made by pull request, with an ADR when the change is architecturally significant,
and bump the version: MAJOR for removed or redefined principles, MINOR for new
principles or sections, PATCH for wording. Reviewers verify compliance on every
pull request.

**Version**: 1.4.1 | **Ratified**: 2026-11-28 | **Last Amended**: 2026-12-07
