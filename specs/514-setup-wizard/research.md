# Research: The setup wizard `af-setup`

## R1 – How the wizard reads the setup list

- Decision: run `python3 scripts/factory_status.py --json` from the repository root and read `setup` (a list in
  walking order; `id`, `state` `done|todo|n/a|null`, `actor`, `check`, `runbook`, `reason`), `step` (a product
  without its first commit is in step `bootstrap`) and `gates`. After each step: run it again and read the
  step's new `state` and `reason` – that is the check (GR-CHAT-007: "a check you run yourself").
- Rationale: US-48 made the state document the single place the checks live; the wizard never re-implements
  them, so a check added later (T-66, T-67) reaches the wizard without a change to it.
- Alternatives: own `gh` calls per step – rejected (two copies of each check, drift).

## R2 – Runbook links without copying

- Decision: each step's link is the `runbook` field of the setup list (`<path>#<anchor>`, core's
  repository; products link to core's runbooks, so the link is `https://github.com/<core>/blob/develop/<path>#<anchor>`
  in a product and the path itself in core). The skill's `references/steps.md` names, per step id, only the
  one action and what the check reads; the bootstrap steps link the product's own
  `docs/runbooks/bootstrap.md` by step number.
- Rationale: ADR-0101 "each step points to its runbook section; the wizard copies no runbook text".
- Alternatives: quoting the commands in the skill – rejected (two sources).

## R3 – The bootstrap of a new product

- Decision: in the new-product entry the bootstrap runs after `gh repo create`, in the target directory,
  following the template's `docs/runbooks/bootstrap.md` steps 2–7: remote (by the protocol `gh` uses), secret
  scanning and push protection for a public repository, the Actions events policy for a public repository (human
  step, before the push), the bootstrap issue (type Task), the first commit `chore: #<n> create the product
  with factory init`, `main` from it, the first push of both branches, default branch `develop` with
  delete-on-merge, close the issue, dispatch every `workflow_dispatch` workflow once. One listed yes covers the
  agent's actions; the runbook's commands are followed, not copied into the skill. A product found in step
  `bootstrap` by the resume entry continues the bootstrap from its first step not done (remote missing, no
  commit, not pushed), each read from git and `gh`, then the setup list.
- Rationale: grilling Q8; the setup list starts only after bootstrap (the state keeps `next` on the bootstrap
  runbook while step is `bootstrap`).
- Alternatives: leave bootstrap to the human – rejected in grilling.

## R4 – The sync App link

- Decision: the one link of `sync-app` in a product is the owner's installations page,
  `https://github.com/settings/installations` for a user owner and
  `https://github.com/organizations/<owner>/settings/installations` for an organisation (read from
  `gh api users/<owner> --jq .type`), with the action "Configure `ai-factory-sync` → Repository access → add
  `<repo>` → Save" (sync-app.md section 2 is the knowledge). Then, on a yes, the agent dispatches core's
  `product-sync.yml` with the current release tag, `product` = the repository and `dry_run` true (sync-app.md
  section 4, step 4) and re-reads the setup list once the run completes. In core the step's action is the core
  settings of section 3 (variable and secret, the secret through the human's terminal).
- Rationale: grilling Q11; the installation has no API (ADR-0101).

## R5 – The eval fixture

- Decision: `skills/af-setup/evals/fixture.py --state <resume|jira|core-new> <target>` builds on the af-factory
  fixture (`p1` for the product states, `core` for `core-new`) and puts a `gh` wrapper in front of the stub,
  as af-orchestrate's fixture does. The wrapper answers the setup reads of `factory_status.py` from a `setup`
  block of the stub's `state.json` (`repo view`, `api graphql` issue types, `api …/contents/.github/sync-products.json`,
  `run list/view --repo <core>`, `api …/actions/policies`, `api …/rulesets`, `api …/environments/jira/…`,
  `secret list --env jira`, `run list --branch develop --event workflow_dispatch`), answers `repo view
  <owner>/ai-factory-<name>` with "not found", logs every call (including `repo create`, `workflow run`,
  `secret set`) in `calls.log` and refuses anything that would change GitHub without the state allowing it.
  The fixture fails unless `af-setup` reached the product (its generated `.claude/skills/af-setup/SKILL.md`).
  The product's `.factory/factory.lock` names `core.repository` already (`factory init` writes it).
- Rationale: grilling Q15; the af-factory fixture already makes a real product with `factory init`.
- Alternatives: a mocked state JSON – rejected: the eval must show the wizard runs the state script.

## R6 – Approvals

- Decision: the skill has the "Approval and workers" section the gated skills share (ADR-0100): the yes for
  `gh repo create`, the bootstrap list, a dispatch, an Environment and a profile write is taken in the session
  that runs the step; a worker never runs them and returns the step to the lead. "Save and run factory init?"
  is a yes too (it writes files outside the checkout).
- Rationale: AGENTS.md (no push or repository settings without the maintainer's yes), ADR-0100 L3.

## R7 – Tool neutrality

- Decision: the skill names the human's terminal command with a note that Claude Code takes it with a leading
  `!` in the prompt (GR-CHAT-006's wording), says "the tool's question interface where it has one" and "where
  the tool can start a session in another folder"; no tool-specific names.
- Rationale: constitution V; the Copilot copy is generated from the same source.

## R8 – FR-61's criterion against the branch

- Decision: FR-61's clauses map to: interview with offered values, validation and confirmation (this skill,
  `references/interview.md`); repository only after the yes (this skill); init next to core (this skill +
  clarify Q1); the `--answers` error without a terminal (US-47, merged: `generator/factory_init.py`); resume at
  the first `todo` (this skill + US-48); one link, one action, own check (this skill, `references/human-step.md`);
  never a secret in the chat (this skill). Every item citing FR-61 (US-47, US-48, US-49) is then done, so FR-61
  becomes `implemented` in this pull request (ADR-0076), with the roadmap row US-49 `done`. Epic E6 also
  names FR-61, but only as the parent of those items (an epic is worked through its items, ADR-0040); FR-37 went
  `implemented` the same way while its epic stayed open (spec 237).
- Rationale: coordinator's refinement of Q19.
