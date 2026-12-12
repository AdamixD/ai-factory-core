# Architecture – ai-factory-core

Arc42-lite with C4 levels 1–2. This describes the target; the parts marked
*planned* do not exist yet (see `docs/structure.md`).

## 1. Goals and constraints
- Standardise how every product repository works with AI agents.
- Build on Spec Kit without forking it; Spec Kit releases every few days, so the
  version is pinned and upgraded deliberately.
- Support Claude Code and GitHub Copilot from one source.
- Work offline and without catalog tokens: distribution is a pull request.

## 2. Context (C4 level 1)

```mermaid
flowchart LR
  dev[Product developer<br/>Claude Code / Copilot]
  lead[Standards owner]
  core[ai-factory-core]
  product[ai-factory-&lt;product&gt; repositories]
  speckit[github/spec-kit<br/>pinned release]
  gh[GitHub<br/>Issues, Actions, PRs]

  lead -->|changes standards and skills| core
  speckit -->|pinned install| core
  core -->|sync pull request from a release tag| product
  dev -->|works through the factory process| product
  product --> gh
  core --> gh
```

## 3. Containers (C4 level 2)

```mermaid
flowchart TB
  subgraph core[ai-factory-core]
    sources[skills/, agents/, rules<br/>planned]
    speckitsrc[speckit/: presets, extension, bundles<br/>planned]
    generator[generator: factory sync, factory init<br/>product mode from a release tag]
    ci[CI checks<br/>now: drift, document IDs]
    docs[docs/ and specs/<br/>now]
  end
  subgraph product[ai-factory-&lt;product&gt;]
    managed[managed layer<br/>.specify, .claude, .github, catalogue, AGENTS.md and .gitattributes blocks]
    local[local layer<br/>.factory/local]
    lock[.factory/factory.lock + manifest.json]
    coresync[CI Core sync<br/>regenerates from core at the lock's tag]
  end
  sources --> generator
  speckitsrc --> generator
  generator -->|writes per manifest| managed
  generator --> lock
  generator -. never touches .-> local
  coresync -->|reads| lock
  coresync -->|compares| managed
```

## 4. Key mechanisms
- **Pinning and drift:** `.factory/speckit.lock.json` holds the Spec Kit version
  and commit; CI reinstalls that commit and compares files.
- **Self-install from HEAD:** core runs its own process from the current HEAD;
  `docs/runbooks/self-install-recovery.md` describes the fallback.
- **Router and repository state:** every session starts with the `af-factory`
  skill, which reads `scripts/factory_status.py --json` (deterministic, standard
  library, managed into products; it first fetches `origin` and fast-forwards a clean
  `develop`), opens the session with an analysis of what needs attention and one to three
  recommendations (the always-on policy `policies/interaction`), names the next skill, and
  refuses steps whose gate is closed; bugs go through `af-triage` first (ADR-0033,
  ADR-0034, ADR-0099). The start rests on an always-on rule in `AGENTS.md` (core's own and
  the products' managed block), which holds in both tools without hooks; where hooks run, a
  start hook adds the brief state read offline (`factory_status.py --format claude|copilot`,
  ADR-0090), and the agent guard `scripts/hooks/agent_guard.py` refuses commands that bypass
  the merge train from one deny list – a best-effort layer above `pre-push`, CI and the merge
  train (ADR-0088, ADR-0105).
- **Withdrawal (FR-51, ADR-0082):** work is withdrawn in the chat: the router
  recognises the intent for a Jira key, an issue or a roadmap row and runs
  `scripts/withdraw.py`, whose preview the person confirms before `--yes` closes the
  work's pull requests first and then the issues as not planned, each with the record
  `Withdrawn by @<login> (on behalf of <name>): <reason>` and the marker
  `<!-- af-withdrawn -->`; `af-roadmap` sets the rows `dropped` on the branch of the Task
  `Record the withdrawal of …` the script opens (a withdrawn issue's branches are stopped). Work merged into
  `develop` is refused. One rule, `scripts/ci/withdrawal_rules.py` (the issue closed as
  not planned, its row `dropped` on `develop`, the record, or the same for its intake
  issue), feeds the router's gates `withdrawn` and `withdrawn-merge` and the merge
  train's refusal, so a parallel session cannot finish withdrawn work; a reopened
  withdrawn issue stays withdrawn and shows as an alarm.
- **Product sync (FR-07, ADR-0021, ADR-0064):** product-mode `factory sync`, run from a
  core checkout at a published release tag, re-applies the managed files, the catalogue,
  the generated files, the `AGENTS.md` and `.gitattributes` blocks (the second sets the register
  merge driver, ADR-0073) and the Spec Kit layers, records them in
  `.factory/manifest.json` and the core repository, tag and commit in
  `.factory/factory.lock`, and opens the pull request `sync/<N>-core-vX.Y.Z` into the
  product's `develop`. Product CI job `Core sync` (workflow `core-sync.yml`, run as on the
  base branch through `pull_request_target`) checks out core – always
  `AdamixD/ai-factory-core` – at the lock's tag and regenerates (`--check`), reading the
  pull request only as data. Core's workflow `Product sync` runs it with `--pr` for every
  product of `.github/sync-products.json` when a core Release is published, with
  installation tokens of the maintainer's sync GitHub App scoped to one product each
  (`docs/runbooks/sync-app.md`); the local run stays the recovery path
  (`docs/runbooks/product-sync.md`). The merge train accepts `Core sync` only from that
  `pull_request_target` workflow.
- **Jira overlay (FR-49, ADR-0078):** a product that sets `external-tracker: jira` mirrors
  `develop` and `main` into a Jira project through one deterministic bot, `tracker-sync`
  (`scripts/tracker_sync.py`, standard library, no LLM, never commits), the only writer to Jira. Its state rule
  lives in `scripts/item_state.py`, which the dashboard collector shares, so Jira and Plan show the same state
  (ADR-0117).
  It runs in its own managed workflow `tracker-sync.yml` (one writer at a time, the `concurrency`
  group of job `Jira`; on an issue's event, on a schedule in working hours, on dispatch), separate
  from CI and the merge train, which never call Jira. A push to `develop` or `main` and a pull
  request's event reach it only through the job `Relay`, which holds no secret, runs none of the
  pull request's code and dispatches mode `project` on the pushed branch or `develop` (FR-65,
  ADR-0109): no run the merge train counts waits in the group, so a cancelled pending bot run never
  stops the train (ADR-0110). Its job `Jira`
  runs only with the overlay on, with the GitHub
  Environment `jira` that gives the platform account's token to `develop` and `main` only; it
  reaches Jira only through the gateway `api.atlassian.com/ex/jira/<cloudId>`. Mode `bootstrap`
  checks the project before any write (`docs/runbooks/jira-overlay.md`). The projection (modes
  `project` and `full`, spec 429) reads the repository – issues and pull requests through the
  GitHub API with read access, the roadmap of `develop`, ancestry and tags from the full history –
  computes one ticket per roadmap row and Bug issue with its state (ADR-0081; a claimed issue – one
  with an assignee, set by the script that creates its work branch – is In Progress until its pull
  request opens, ADR-0109), and writes Jira
  only: tickets registered in the creating call, the register in the platform account's
  properties, corrections with a fuse; its alarms live in the run's report, which the router reads
  (`github.tracker`, spec 449). The intake gate (spec 435, FR-53) runs in the same modes: a person's ticket in "Ready
  for AI Intake Review" with exactly this repository's label becomes one GitHub issue with the
  label `intake` and the ticket's text between markers, written with the workflow's `issues:
  write` token; the issue follows the ticket until an intake session claims it; "not this
  product" (the label `wrong-product`, set in the chat) sends the ticket back to Refining; tickets
  no repository can take are warnings (ADR-0079, ADR-0080, ADR-0083). The agent side (spec 449,
  FR-57) only reads: `scripts/tracker_read.py` with a person's `JIRA_READ_TOKEN` resolves a key to
  its Ref, fetches an intake ticket's comments and attachments into a cache outside the repository
  and compares its snapshot before the pull request; the router shows the alarms of the latest run of the bot first
  and dispatches the bot on "check Jira"; a spec names its intake ticket in a `**Jira**` line.
- **Managed and local layers (ADR-0013):** sync writes only the files of the manifest and
  the Spec Kit paths; a managed file changed locally (hash differs from the manifest) is
  not overwritten but listed as a conflict in the sync pull request, and `Core sync` stays
  red until it is resolved; `.factory/local/` and text outside the `AGENTS.md` and `.gitattributes`
  blocks are never touched. A sync pull request whose diff stays within those files skips `Spec
  artefacts`, `Review record` and `Catalogue` (helper `scripts/ci/sync_exemption.py` as it is
  at the merge base, ADR-0064); anything else on a `sync/` head is checked like `feat/`.

## 5. Decisions
See `docs/adr/README.md`.

## 6. Risks
| Risk | Mitigation |
|---|---|
| Spec Kit API changes between releases | exact pin, drift test, monthly upgrade PR |
| A broken HEAD blocks core's own process | recovery from the last tag; fixture product test in CI (`Init smoke`: init, then product-mode `factory sync --check --unreleased`, ADR-0064) |
| Claude and Copilot integrations conflict in one repository | settled for Spec Kit 1.5.0 (spec 463): both are installed, `claude` the default, the extension command rendered for each through `specify integration use`; the drift check and the init smoke cover both |
| Branch protection depends on the plan (ADR-0089): rulesets on `main` and `develop` where GitHub offers them, applied by the administrator with `scripts/setup_rulesets.py` (core by the maintainer after T-67); a private product on GitHub Free has none | where rulesets exist, GitHub refuses direct and force pushes and merges before the checks; everywhere, CI checks (`Through a pull request`), the `pre-push` hook, the merge train and review discipline (ADR-0002, ADR-0088); a new job is required only after the script runs again |
