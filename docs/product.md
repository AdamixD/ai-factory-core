# ai-factory-core

The spec-driven development process, skills, standards and guardrails that every
`ai-factory-<product>` repository is created from and kept in step with – built with that same process.

## Problem
Every team works with coding agents differently: quality is uneven, decisions stay in chat
sessions and are lost, and standards are copied by hand and drift apart between repositories
(design vault hub 2026-11-28; the first pilot products, E4).

## Users
| User | Goal | Their words |
|---|---|---|
| Product developer | takes a product feature from its issue to a merged pull request with an agent | "what next" |
| Standards owner (tech lead) | sets the process, stacks and guardrails once and sees them hold in every product | "guardrails" |
| Core maintainer | decides, builds and releases core with its own process | "accepted" |

## North Star and input metrics
- North Star: the share of product features merged through the agent-guided path (issue →
  grilling → spec → review → merge train) with every gate passed and no manual process fix,
  counted per core release over the product repositories.
- Inputs: the time from `factory init` to a product's first merged feature; the manual fixes of
  standards in product repositories (target: 0); the share of pull requests that pass review in
  the first round.

## Goals
- G-1 A new product starts from one command with a repository that passes its own CI and has the
  process in place.
- G-2 Every change, in core and in products, follows one spec-driven path whose gates an agent
  cannot skip.
- G-3 Decisions outlive the session: requirements, ADRs and specs in the repository are the state,
  never the chat.
- G-4 Products stay in step with core through sync pull requests from core releases, with no
  standard copied by hand.
- G-5 Standards and guardrails are enforced by checks that cite their rule IDs, the same for every
  product of a stack.
- G-6 Where the work stands is visible without reading any chat.

## Scope
- The process (Spec Kit at a pin, core's presets, extension and bundles), the skills and agents
  that guide it, the stack packages with their templates and checks, the organisation guardrails
  and UI catalogue, their distribution to products, and the view of where the work stands.
- Core is built with its own process: its own requirements, ADRs, specs and roadmap.

## Non-goals
- A Spec Kit fork or a private Spec Kit catalogue: core follows upstream at a pin.
- Hosting product environments: core runs no environment; it delivers the means to deploy, and
  products deploy to their own platform (Azure; the deployment workflow is US-31 in E9, `v0.5.0`) (#332 R3-7).
- Coding agents other than Claude Code and GitHub Copilot in the VS Code Copilot harness (FR-44,
  FR-58, ADR-0086); Copilot's other harnesses and features that only they have are out (E6).
- Domain code: templates hold none; each product owns its domain.

## Constraints
- Repository visibility: public; examples and fixtures use fictitious data only (ADR-0046).
- Data: no product or personal data.
- Platform: GitHub (issue types, Actions, the merge train), Claude Code, GitHub Copilot in VS Code
  (E6), Spec Kit at the pin
  in `.factory/speckit.lock.json`.

## Links
- Requirements: `docs/requirements/requirements.md`.
- Roadmap: `docs/roadmap.md` (FR-31, ADR-0044). Glossary: `docs/GLOSSARY.md`.

## Sources
- Design vault hub 2026-11-28; the maintainer's feature grilling of #354, 2026-12-08 (D5, option B)
  and the answer on the North Star and goals (#361).
