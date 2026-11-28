# Glossary

| Term | Meaning |
|---|---|
| core | This repository: the process, skills, standards and guardrails shared by all products. |
| product | A repository `ai-factory-<name>` built with the process core provides. |
| Spec Kit | `github/spec-kit`, the spec-driven development toolkit core builds on. |
| preset | Spec Kit primitive that overrides templates and commands; core ships a base preset and one per stack. |
| extension | Spec Kit primitive that adds commands and hooks; core ships the `ai-factory` extension. |
| bundle | Spec Kit primitive that installs a set of presets and extensions with pinned versions. |
| pin | The exact Spec Kit version and commit recorded in `.factory/speckit.lock.json`. |
| drift | A difference between installed Spec Kit files and the pinned upstream. |
| sync pull request | Pull request `sync/core-<version>` that brings a core release into a product. |
| managed layer | Files a product receives from core (prefix `af-`, tracked by hashes); not edited locally. |
| local layer | `.factory/local/`; product-specific customisation that sync never touches. |
| profile | `.factory/factory.yaml`; describes a repository (kind, UI, stacks). |
| guardrail | An organisation rule; severity `must` means an automated CI check. |
| grilling | Rounds of questions with recommendations that resolve open decisions before specify. |
| spec | `specs/<feature>/`; the immutable record of one feature. |
| living docs | `docs/`; the current state of the product, updated in the same pull request as the change. |
