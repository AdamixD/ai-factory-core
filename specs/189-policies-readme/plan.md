# Implementation Plan: `policies/README.md` – guardrails explained for people and agents

**Branch**: `docs/189-policies-readme` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

One hand-written file in `policies/` that gathers what ADR-0016, ADR-0017, ADR-0047 and ADR-0058
decided about guardrails, in the order a reader needs it, linking to the sources instead of copying
them. Based on T-04 (#167), whose coverage script and constitution VI it describes.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`policies/` is outside `docs/`) |
| II. `docs/` living state | Pass – `docs/structure.md`, roadmap |
| III. Stable IDs | Pass – no new ID |
| VI. Guardrails are checks | Pass – the README restates VI, it adds no rule |

## Design

1. Sections: what a guardrail is; anatomy of a rule; levels and "advisory"; IDs; scope; where a rule
   reaches; checks and coverage; lifecycle; exceptions.
2. Domains are described in general (the directories are the list), so domains added by other items
   need no edit.
3. The generator reads only `policies/<domain>/POLICY.md` (`load_policies` iterates directories),
   so the README needs no generator change; `factory sync --check` proves it.
4. `docs/structure.md` lists the file next to `policies/<domain>/`; roadmap T-03 done.
