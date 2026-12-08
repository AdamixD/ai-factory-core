---
status: accepted
date: 2026-11-29
decision-date: 2026-11-29
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0016
---
# ADR-0017 Claude target of the generator – one rules file per domain with `paths` and a narrow always-on set

## Context and Problem Statement
ADR-0016 ("Generator for two agents") plans one rules file per domain per agent and
always-on instructions through `AGENTS.md`. Three questions were left open:
- do skills need a separate location;
- how `paths` really behaves (headless runs, subagents);
- what one file per domain costs compared with atomic files.

PoC F1.2 (issue #14, branch `spike/14-claude-target`, commit `505dfdf`, Claude Code
2.1.309) showed that `paths` loads a rule lazily, also in `claude -p` and in
subagents – but **only after a matching file is read (Read)**; a `grep` search does
not pull it in.

How does the generator in F1.5 emit the Claude target? The Copilot target is F2.5.

## Decision Drivers
- minimal context cost in every session
- security rules must always be visible, not only after a matching file is read
- no collision with files installed by Spec Kit (drift test)
- a tool-neutral source (ADR-0008): the generator maps only the scope
- simplicity: no extra mechanisms in v0

## Considered Options
1. One file per domain with `paths` + a narrow list of always-on domains (without `paths`)
2. One file per domain, always with `paths` (ADR-0016 literally)
3. Atomic files (one per `GR-…` rule) with `paths`
4. Everything always-on (rules in `AGENTS.md`)

## Decision Outcome
Chosen option: "1". `paths` is cheap and lazy but only a hint: an agent that only
creates new files or searches code may never see the rule. For a few domains (for
example `secrets`) that is unacceptable, and always-on costs little for a short list.

| Element | Claude target in `factory sync` v0 |
|---|---|
| Scoped rules | `.claude/rules/af-<domain>.md`, one file per domain; frontmatter only `paths` as a YAML list (globs from the stack profile, `.factory/factory.yaml`); body: a "generated – do not edit" header and `GR-… MUST|SHOULD: sentence` with an Incorrect / Correct pair; no rationale (it stays in `policies/<domain>/POLICY.md`) |
| Always-on domains | a policy marked `applies-to: always` in the source gets the same file **without `paths`**, loaded at start; the list stays short and every addition is justified in `POLICY.md` |
| General always-on | `AGENTS.md` (canonical) and `CLAUDE.md` containing only `@AGENTS.md` (the PoC confirmed the content loads once) |
| Skills | `.claude/skills/af-*` copied from `skills/<name>/`, one location next to `speckit-*`; the generator and its manifest (`.factory/manifest.json`) cover only `af-*` |
| Extension commands | `speckit-ai-factory-*` are installed by `specify extension add`; the generator does not emit them |
| Guarantee | a `MUST` is guaranteed by its CI check (ADR-0016), not by a rule in the agent's context |

### Consequences
- Good: the session cost grows only by the `always` domains; scoped rules cost
  about 160 tokens per domain and only when matching files are worked on.
- Good: no collision with Spec Kit.
- Good: the Copilot mapping (F2.5) is `paths` → `applyTo`, and `always` domains go
  to `copilot-instructions.md`.
- Bad: a new policy source field `applies-to`, to be covered by the schema (F1.5)
  and the policy drafts (F0.5).
- Bad: a scoped rule does not fire when files are only created; process skills
  (`af-prototype`) must tell the agent to read the reference slice before writing.

### Confirmation
- Generator tests in F1.5: every policy gives exactly one `af-<domain>.md`;
  `paths` is present if and only if `applies-to` is not `always`; `CLAUDE.md` is
  exactly `@AGENTS.md`; `factory sync` does not modify files in Spec Kit's manifest.
- An optional canary smoke test (`spike/harness.py` on the spike branch), run by
  hand, not as a blocking pull request job.

## Pros and Cons of the Options

### 1. File per domain with `paths` + narrow always-on
- Good: cheap, and security rules are always visible; consistent with ADR-0016.
- Bad: an extra `applies-to` field and the risk that the `always` list grows.

### 2. File per domain, always with `paths`
- Good: simplest, ADR-0016 literally.
- Bad: the `secrets` rule is invisible when the agent creates a new file or only
  searches (PoC: `grep` does not load it).

### 3. Atomic files
- Good: in theory a more precise match.
- Bad: about 30 % larger because of the repeated frontmatter; with the same glob
  they load together, in no fixed order, so they save nothing.

### 4. Everything always-on
- Good: always visible, independent of tools.
- Bad: the cost of every session grows with the number of policies; against the
  advice to keep `CLAUDE.md` under 200 lines.

## More Information
- Migrated from vault:ADR-0023 (accepted 2026-11-29). The owner accepted the
  agent's recommendation from the PoC.
- Refines ADR-0016 (section "Generator for two agents"); does not supersede it.
- Evidence: issue #14, branch `spike/14-claude-target` (never merged); Claude Code
  memory documentation, https://code.claude.com/docs/en/memory.
- Related: ADR-0008 (one skill set), ADR-0013 (managed files and manifest).
