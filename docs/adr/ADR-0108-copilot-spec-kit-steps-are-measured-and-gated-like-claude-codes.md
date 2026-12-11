---
status: accepted
date: 2026-12-11
decision-date: 2026-12-11
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0107
---
# ADR-0108 Copilot Spec Kit steps are measured and gated like Claude Code's

## Context and Problem Statement
ADR-0107 gates the Spec Kit steps of a full-path pull request on the execution record: a step that no measured
tool shows as invoked fails CI `Review record`, and a step is only *unverified* (a warning) while some measured
tool has `steps: null`. When ADR-0107 was decided, the Copilot adapter of the session sources (ADR-0095) read an
assumed record format with no step marker, so its consequence was "a Copilot session's steps only warn".

T-73 (#495, spec 495) verified the format on a real VS Code Copilot-harness session (Copilot runtime 1.0.122,
VS Code 1.150.0, 2026-12-11; `docs/runbooks/copilot-harness-test.md`). The record marks every skill invocation
with `skill.invoked`: `trigger: user-invoked` for a slash command (`/speckit-specify`) and `agent-invoked` for a
skill the model loads with its `skill` tool. Both paths are marked, so the adapter can measure Copilot steps
(spec 495 grilling Q2, Q3), and then a measured Copilot tool has `steps` (an object) instead of `null`. How does
the gate treat a Copilot session from now on?

## Decision Drivers
- FR-64: a step done by hand must not reach `develop` unnoticed, whichever agent tool ran it.
- One rule for every tool: the evidence comes from the record, not from which tool wrote it (ADR-0095).
- A gate must not fail a step that was really invoked (spec 495 grilling Q3).

## Considered Options
1. Measure Copilot steps and gate them like Claude Code's.
2. Measure Copilot steps for the timeline but keep them unverified (warnings) in the gate.

## Decision Outcome
Chosen option: "1", because both invocation paths are marked in the verified record, so the same evidence rule
can hold for both tools.

- The Copilot adapter takes a step from `skill.invoked` `data.name` (`speckit-<step>` gives `<step>`,
  `af-code-review` gives `review`, one rule with the Claude Code adapter), whatever its `trigger`, in any part
  of the session, a subagent's included; never from a file read of a `SKILL.md` or from message text.
- A measured Copilot tool therefore has `steps` (possibly `{}`), and ADR-0107's evidence applies unchanged: a
  Spec Kit step a Copilot session does not show is *not invoked* and fails unless overridden, as for Claude Code.
- *Unverified* remains only for a measured tool whose records cannot show steps; there is none today. If a
  later Copilot version drops either marker, the adapter reports its steps unknown again (spec 495, clarify),
  and the warning returns.

### Consequences
- Good: Copilot features need no override for steps invoked in Copilot, by slash command or by a worker's model.
- Good: one gate for both tools; ADR-0107's Neutral consequence about Copilot warnings no longer applies.
- Bad: a product whose Copilot features relied on the warning now fails CI for a step done by hand; it redoes
  the step through its skill or records the maintainer's override (ADR-0107 point 2).
- Bad: the rule rests on one verified Copilot version; a format change needs the runbook's check again.

### Confirmation
`scripts/tests/test_session_sources.py` (`CopilotAdapter`: steps by slash command and by the model, none from
another skill or a file read, the feature hook no Spec Kit step, and `record_rules.step_states` giving
`not invoked` instead of `unverified` for a Copilot-only record).

## Pros and Cons of the Options

### 1. Measure and gate like Claude Code
- Good: the same evidence for every tool; a step done by hand in Copilot is caught.
- Bad: stricter for products than ADR-0107's text promised for Copilot.

### 2. Measure, but keep Copilot steps as warnings
- Good: no product that relied on the warning fails.
- Bad: a second rule per tool, and a step done by hand in Copilot reaches `develop` with a warning only, which
  FR-64 exists to prevent.

## More Information
- Refines ADR-0107 (its evidence rule stays; its Neutral consequence about Copilot warnings no longer applies).
- Related: FR-64, FR-38, ADR-0095, ADR-0096; roadmap T-73 (#495); spec 495 (research R5).
