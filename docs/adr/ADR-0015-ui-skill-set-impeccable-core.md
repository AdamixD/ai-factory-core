---
status: superseded
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by: ADR-0037
---
# ADR-0015 UI skill set – Impeccable as the core, ui-ux-pro-max as an option

## Context and Problem Statement
Products with a UI (React) need a style brief, a clickable prototype and a UI
review. An earlier decision (vault:ADR-0009, superseded) chose a UI skill set with
Impeccable at its core; a detailed comparison of ui-ux-pro-max and Impeccable then
showed that the role of ui-ux-pro-max and the safeguards around Impeccable had to
be made precise.

## Decision Drivers
- one voice on style
- review and CI
- security
- context cost

## Considered Options
1. Impeccable as the only core, ui-ux-pro-max as a narrow option
2. An equal pair (ui-ux-pro-max as the basis of the brief)

## Decision Outcome
Chosen option: "1".

| Element | Decision |
|---|---|
| Core | Impeccable, the only owner of `DESIGN.md` (format google-labs-code/design.md with lint / export) |
| Review | `critique` always runs in the `reviewer-ui` subagent (up to about 200k tokens, impeccable#1638) |
| Safeguards | live Apply (`bypassPermissions`, impeccable#1703) and telemetry (impeccable#1452) are off |
| ui-ux-pro-max | narrow option: palette and font inspiration, the checklist of 141 guidelines; a copy pinned to a SHA, no plugin, no CLI, no forks, no `design` skill |
| Rest of the set (from vault:ADR-0009) | selected skills by Emil Kowalski (`emil-design-eng`, `review-animations`, `animate`, `break-ui`, `pick-ui-library`), shadcn MCP, Vercel `web-design-guidelines`, `accessibility-engineering` (addyosmani), axe-core in CI, Motion AI Kit (when Motion is used); optional Figma MCP, Mobbin MCP |
| Rejected | transitions.dev (non-standard licence, until a legal decision), taste-skill and zivtech a11y (GPL-3.0) |

### Consequences
- Good: a safe Impeccable configuration in core.
- Bad: the configuration patches must be kept up to date with Impeccable upgrades.
- Bad: dependence on one tool.

### Confirmation
Pilot: formula-maker with ui-ux-pro-max inspiration, blade-maker without; compare
the number of `reviewer-ui` findings.

## Pros and Cons of the Options

### 1. Impeccable core, ui-ux-pro-max option
- Good: consistent style.
- Good: review and CI from one tool.
- Bad: dependence on one tool.

### 2. Equal pair
- Good: rich style data.
- Bad: poor fit for applications (ui-ux-pro-max#613), incomplete tokens, malware in
  forks (ui-ux-pro-max#614).

## More Information
- Migrated from vault:ADR-0019 (accepted 2026-11-28; summarised in ADR-0001),
  which supersedes vault:ADR-0009; the parts of vault:ADR-0009 still in force are
  listed under "Rest of the set".
- Related: ADR-0011 (UI skills only for `ui: full`).
