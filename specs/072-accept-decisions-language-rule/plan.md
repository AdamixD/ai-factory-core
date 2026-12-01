# Implementation Plan: Accept the decisions of #65, #63 and #61; data in another language in constitution VIII

**Branch**: `docs/72-accept-decisions-language-rule` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

## Summary

Status changes in `docs/`, one principle reworded in the constitution and the texts that
repeat it, a preset and bundle patch release, and a CI flag. No code, no new ADR or FR.

## Technical Context

Markdown and YAML only; Spec Kit pin v1.4.5 (`6ba8bee`) for the preset reinstall
(`docs/tech.md`, "After changing a preset or bundle source"); `uv run generator/factory_sync.py`
for the generated copy of the `standards` checklist.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (changes outside `docs/`) |
| III. Stable identifiers | Pass – no new IDs |
| VIII. English | Amended here (1.2.0); everything written in this PR is English |
| Governance | MINOR bump with Sync Impact Report; reasoning in accepted ADRs |

## Design

1. ADR frontmatter `status: accepted`, `decision-date: 2026-12-01`, a first bullet in "More
   Information"; ADR-0015 `superseded`, `superseded-by: ADR-0037`; index rows; FR rows.
2. Constitution VIII: "Everything this repository writes (code, docs, skills, commits) is in
   English. Content that is data in another language keeps its language: translations of the
   user interface, verbatim quotes of people (such as the maintainer's override reasons) and
   material that stands for a source in another language (ADR-0023, ADR-0036, ADR-0037)."
3. The same rule in the product constitution template (principle VIII), core's `AGENTS.md`,
   `stacks/common/template/AGENTS.md` and `af-code-review` `references/axis-standards.md`
   item 5 (plus its generated copy).
4. Preset `ai-factory-base` and the bundles that pin it (`ai-factory`, `ai-factory-react`)
   0.1.0 → 0.1.1; reinstall at the pin.
5. `enable-cache: false` on the four `setup-uv` steps of `.github/workflows/ci.yml`.

## Decisions taken in planning (for the maintainer's approval)

1. One general rule, no list of exceptions; existing ADR texts are not rewritten (acceptance
   notes point at the amended principle).
2. The products' copies change now in the template; existing products get them with product
   sync (F2.3).
3. The products' managed `ci.yml` keeps its `setup-uv` cache (out of scope; products may have a
   lock file).
