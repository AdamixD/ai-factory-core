# Roadmap – ai-factory-core

The detailed task list is maintained in the design vault; this file is a
summary of phases and milestones, not a product roadmap: it has no Stage, no
epic rows and no `E<n>`, `US-<nn>` or `T-<nn>` IDs, and CI `Roadmap` skips it in
core. Core's work items are its GitHub issues, each typed User Story, Bug or
Task, with an optional epic (ADR-0040, ADR-0043).

| Phase | Goal | Milestone |
|---|---|---|
| F0 Decisions | foundational decisions recorded | KM1: repository created |
| F1 Core MVP | core bootstrapped and building itself: pin and drift test, constitution, `docs/`, Claude + Copilot PoC, branch template PoC, core skills, `factory sync` v0, base preset and the `react` stack package, `ai-factory` extension, bundle | KM2: core runs its own process |
| F2 Stacks and distribution | the `fastapi` stack package (`node` later as its own package, ADR-0048), stacks composed as building blocks (ADR-0047), UI skill set, sync pull requests to products, dashboard v0 and graph | KM3: products receive core by sync PR |
| F3 Pilot | three product repositories initialised and changed through the process | KM4: pilot complete |

## Done
- F1.1 bootstrap: Spec Kit v1.4.5 pinned with a drift test, constitution 1.0.0,
  `docs/` spine, document ID checks, CI.
- F1.9 merge train and branch protection by convention (ADR-0002, PR #2).
- F1.10 union merge for the shared registers and a local branch update in the
  merge train (ADR-0003, PR #11).
- F1.3 work branches `<type>/<issue>-<slug>` and spec directories from the issue
  number through the core extension `ai-factory` (ADR-0004, issue #12).
- F1.7 accepted design-vault ADRs scoped to core migrated in English as
  ADR-0005 to ADR-0017 (issue #15).
- F1.8 commit message check: pull request titles and commits follow Conventional
  Commits with the issue number (NFR-07, ADR-0018, issue #16). `Co-Authored-By` is not
  checked; semantic-release is deferred until core has releases.
