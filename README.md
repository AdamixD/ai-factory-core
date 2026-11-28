# ai-factory-core

The core of **AI Factory**: a spec-driven, agent-assisted development process for
product repositories (`ai-factory-<product>`), built on
[github/spec-kit](https://github.com/github/spec-kit).

Core ships the process (Spec Kit presets, an extension and bundles), skills for
Claude Code and GitHub Copilot, per-stack standards and organisation guardrails,
and delivers them to products through sync pull requests. Core is built with its
own process.

> Status: bootstrap (F1.1). Spec Kit v1.4.5 is installed and pinned; the factory
> tooling itself arrives in later F1 tasks – see `docs/roadmap.md`.

## Start here
| You want to… | Read |
|---|---|
| understand the goal | `docs/product.md` |
| know the principles | `.specify/memory/constitution.md` |
| find your way around | `docs/structure.md` |
| see the decisions | `docs/adr/README.md` |
| see the requirements | `docs/requirements/requirements.md` |
| work with an agent | `AGENTS.md` |

## Branches
`develop` is the default and integration branch; `main` is production. Work
branches: `<type>/<issue>-<slug>`.
