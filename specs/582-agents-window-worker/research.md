# Research: af-worker in the VS Code Agents window (#582)

## R1. Why the Agents window listed only `af-reviewer`

- **Decision**: The T-64 throwaway product had no `af-worker.agent.md`; the generator is correct.
- **Rationale**: The product was generated at core `50d139e` (2026-12-10 14:49); `agents/af-worker.md`
  arrived in `c2e8af04` (2026-12-10 19:21). The probe on the maintainer's Windows machine
  (2026-12-11, VS Code 1.150.0, commit `c1c08d4b`) found `.github/agents` without `af-worker.agent.md`
  (last change 2026-12-10 16:31). After copying in the current generated file and eight probe agents
  and reloading the window, the Agents window and the Editor chat (Agent mode) listed the same
  agents: the six built-ins (`explore`, `general-purpose`, `rubber-duck`, `code-review`, `research`,
  `security-review`), `af-reviewer`, `af-worker`, every probe and every T-64 agent. `p582-full`
  (af-worker's `tools`) ran as a subagent and answered exactly. Customizations → Agents showed the
  21 workspace agents without a warning.
- **Alternatives considered**: (B) the agent host drops an agent whose `tools` holds a name it does
  not know (`agent`, `todo`, `edit`) – refuted: probes with no `tools`, `[todo]`, `[agent]` and the
  full set were all listed; GitHub's custom-agents configuration reference also says unrecognized
  tool names are ignored. (C) `subagents.disabledSubagents` in the user's Copilot settings – not
  needed once A explained the miss. (D) a stale agent-host catalogue (microsoft/vscode#336062) – a
  reload was part of the probe; the cause was the missing file.

## R2. What the fix changes

- **Decision**: Record the result in `docs/runbooks/copilot-harness-test.md` and add a repeat rule;
  change no code (grilling Q1, outcome A).
- **Rationale**: The test bed, not the product of `factory sync`, was wrong. A repeat rule that
  regenerates the product from the core commit under test and checks `.github/agents` against the
  agents the profile selects would have caught it before the T-73 run.
- **Alternatives considered**: a generator test or a CI smoke for `af-worker.agent.md` – the
  existing `factory sync --check` and init smoke already generate it; the gap was a manual test bed
  outside CI. Changes to `TOOL_NAMES`, an ADR refining ADR-0091 and a sequential fallback in
  `af-orchestrate` (grilling Q2–Q6) – not needed under outcome A.

## R3. Observations without action

- A session opened in the repository's parent folder listed only the six built-ins: a session sees
  the custom agents of the folder it is opened in.
- Both surfaces also listed 21 entries `vscode-agent-<hash>` that Customizations → Agents does not
  show; they are VS Code's own and outside this repository.
