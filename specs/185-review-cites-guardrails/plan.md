# Implementation Plan: Review cites and weighs `GR-` guardrail rules

**Branch**: `feat/185-review-cites-guardrails` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

## Summary

Text changes in the review skill's sources (checklist, skill, record example, reviewer agent), a new
eval fixture state and two eval cases, regenerated agent files and docs. No code path of CI changes.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`skills/`, `agents/`, `.claude/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, roadmap |
| V. One source, two agents | Pass – sources edited, `factory sync` regenerates `.claude/` |
| VI. Guardrails are checks | Pass – review stays advisory in the 1.4.0 sense |

## Design

1. `skills/af-code-review/references/axis-standards.md`: item 1 – cite the rule, the level sets the
   severity whichever item found it, P1 for a SHOULD that is a user-visible defect, review judges
   intent (`.catch(() => null)` as the example); item 6 – no "error swallowed silently", defer to
   item 1 when a rule covers the problem.
2. `skills/af-code-review/SKILL.md` "Cites" and `agents/af-reviewer.md`: the same rule in one sentence.
3. `references/review-record.md`: R1-2 and R2-1 cite GR-LOG-004 (SHOULD, "event name") instead of
   GR-LOG-002 (MUST) at P2.
4. `evals/fixture.py`: state `guardrails` = `clean` with `SEARCH_CLIENT_SWALLOWED`, a client that
   turns a failed request into an empty list through `.catch(() => null)`; `evals.json`: cases
   `en-guardrail-swallowed-error` and `pl-guardrail-swallowed-error`.
5. `uv run generator/factory_sync.py`; `docs/tech.md` code review paragraph; roadmap US-06 done.
6. Run the en eval once in a fresh fixture and record it in `evals-results.md`.
