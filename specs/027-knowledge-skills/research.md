# Research: Core knowledge skills

## R1 Skill format and invocation
- Decision: agentskills.io frontmatter only; every skill model-invoked with a
  trigger-bearing description of at most 300 characters.
- Rationale: `skills-ref` 0.1.1 rejects other fields; the generator (F1.5) emits
  one source for Claude Code and Copilot (ADR-0008).
- Alternatives: user-invoked skills (`disable-model-invocation`) – not expressible
  in the shared format.

## R2 Glossary in `af-grilling`
- Decision: a reference file `references/product-level.md`, loaded only for
  product- or epic-level grilling.
- Rationale: one description less in every session; feature grilling stays short
  (progressive disclosure). Upstream composes `grill-with-docs` the same way.
- Alternatives: a separate `af-domain-model` skill (maintainer rejected).

## R3 Handoff location
- Decision: OS temporary directory, never the working tree; a decision sweep
  first.
- Rationale: transient state; durable homes exist (FR-10 says "ADRs,
  clarifications or a handoff"); NFR-08 makes closed spec directories immutable.
- Alternatives: `specs/<feature>/handoff.md`, `docs/handoffs/` (maintainer
  rejected).

## R4 Licence
- Decision: `license: MIT (adapted from mattpocock/skills; see LICENSE.txt)` and
  the upstream MIT notice in `LICENSE.txt`; `metadata.upstream` and
  `metadata.upstream-commit`.
- Rationale: MIT requires the notice with every copy; the generator copies whole
  directories.

## R5 Tool neutrality
- Decision: describe actions, not tools: "ask the maintainer one question per
  decision, recommended option first", "load the `af-adr` skill", "dispatch a
  sub-agent or search yourself".
- Rationale: ADR-0008; Copilot has no equivalent of every Claude tool.
