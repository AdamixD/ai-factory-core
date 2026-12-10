# Contract: the skill `af-setup`

## Frontmatter

`name: af-setup`; `description` says what it does (sets up a repository after `factory init`: a new product
from core by interview, and the setup list from its first open step) and when to use it ("set up a new
product", "continue the setup", the router's `next` names it, the gate `setup-incomplete`). No
`metadata.scope`.

## Entries

| Entry | Where | Trigger | Ends with |
|---|---|---|---|
| new product | core only (`profile.kind` `core`) | "set up a new product" | hand-over to a session in the new repository; the core sync-list Task proposed |
| resume | any repository | "continue the setup", the router's `next`, the gate | every step `done` or `n/a`, or the list of the skipped and unknown steps |

New product in a product repository → it says the entry runs from core and offers the resume entry.

## What each reply holds

- Interview (GR-CHAT-005): round 1 – the offered values for confirmation plus product name and visibility;
  round 2 only on Jira yes; then one table of every value and "save and run factory init?". One question per
  decision, recommended option first (GR-CHAT-004), through the structured question interface where the tool
  has one.
- Human-only step (GR-CHAT-007): one link, one action, "tell me when it is done" and "skip for now"; then the
  agent's check (the setup list re-read) and the new state with its reason.
- Agent step that changes GitHub: what it will do (the command's effect) and a yes; then the check.
- Secret: the terminal command with the secret's name and destination, never a request for its value; the
  check reads only presence.
- End of a run: the setup list's states, the skipped steps, the unknown ones with their reason, and one next
  step (GR-CHAT-002).

## References

- `references/interview.md` – the parameters (data-model "Interview values"), rounds, validation messages,
  the table, the answers file, the Jira block, GR-CHAT-005.
- `references/human-step.md` – the shape of a human-only step, skip for now, not applicable, secrets,
  GR-CHAT-007 (and a pointer to the always-on GR-CHAT-006).
- `references/steps.md` – per setup step id: actor, the link (the `runbook` field), the one action in core and
  in a product, the check; the bootstrap steps 2–7 by runbook step; the green-base read of the resume entry.

## Not in the skill

Runbook text (linked), the checks (the state script's), `factory init`'s parameter handling (US-47).
