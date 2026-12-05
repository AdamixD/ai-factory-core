# Product – ai-factory-core

## North Star
A new product repository goes from `factory init` to its first merged feature
only through the agent-guided path, with no manual process setup.

Input metrics:
- time to first merge,
- share of features that pass every gate,
- number of manual standard fixes in product repositories (target: 0).

## Users and problem
- **Product developers** working with Claude Code or VS Code + GitHub Copilot.
- **Tech lead / standards owner** of the organisation.

Problem: every team works with agents differently, which gives uneven quality and
no trace of decisions.

## What core provides
- the process: Spec Kit presets, the `ai-factory` extension and per-stack bundles,
- skills and agents generated for both Claude Code and GitHub Copilot,
- standards per stack and organisation guardrails, enforced in CI,
- distribution to products through sync pull requests from core releases,
- status visibility (dashboard) and a per-repository knowledge graph.

Core is built with its own process (dogfooding): it has its own
`docs/requirements/`, `docs/adr/` and `specs/`.

## Scope
- Requirements: `docs/requirements/requirements.md`.
- Plan, stages and work items: `docs/roadmap.md` (FR-31, ADR-0044).

## Out of scope (for now)
- A Spec Kit fork or a private Spec Kit catalog.
- Hosting product environments (Azure is the products' target platform, not core's).
