# Implementation Plan: Tool-neutral skills and agents

**Branch**: `chore/465-neutral-skills` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

Rewrite the few tool-specific passages of the `af-*` skills, `af-reviewer` and GR-GIT-002 by intent (ADR-0091), add one eval case for the one-agent-at-a-time fallback, and regenerate.

## Technical Context

Markdown sources under `skills/`, `agents/`, `policies/git/`; generated copies under `.claude/` by `uv run generator/factory_sync.py`. One code change: `Agent` joins the allowed agent tools in `generator/factory/agents.py`; the rest of the generator belongs to US-42.

## Constitution Check

- English artefacts (VIII): yes. Generated files are not edited by hand: regenerated. Docs in the same pull request: the `af-reviewer` sentence of `docs/tech.md`. Spec Kit path: this spec.

## Design

| File | Change |
|---|---|
| `skills/af-code-review/SKILL.md` step 5 | start `af-reviewer` per axis, in parallel where the tool can, else one after another, else the lead reviews in sequence; the checklist named by its path in the tool's copy of the skill |
| `skills/af-code-review/references/axis-standards.md`, `axis-data.md` | "the generated `af-<domain>` rule files of your tool" instead of `.claude/rules/af-*`; fallback `.factory/policies.md` |
| `skills/af-code-review/references/review-record.md` | the model in the examples is only an example |
| `agents/af-reviewer.md` | no `skills:`; read the named checklist file; the severity scale stated |
| `skills/af-grilling`, `af-merge` | helper agent and long-running command by intent |
| `skills/af-grilling`, `af-triage`, `af-derive-model` | first `/speckit-specify` mention: "as your agent invokes it" |
| `policies/git/POLICY.md` | GR-GIT-002 example with a generic agent |
| `skills/af-code-review/evals/evals.json` | eval `en-one-at-a-time` |
| `docs/tech.md` | the `af-reviewer` sentence and the allowed agent tools |
| `generator/factory/agents.py`, `generator/tests/test_agents.py` | `Agent` in `TOOLS`; a test that an agent with `Agent` syncs |

## Project Structure

### Documentation (this feature)

`specs/465-neutral-skills/`: `spec.md`, `plan.md`, `tasks.md`, `review.md`.

## Complexity Tracking

None.
