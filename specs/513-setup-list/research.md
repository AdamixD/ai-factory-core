# Research: the setup list (#513)

Facts read on 2026-12-10 against `AdamixD/ai-factory-core`, `ai-factory-formula-maker` and
`ai-factory-report-service`.

## R1 Where the setup facts are read

- Decision: a function `read_setup_facts(gh)` runs inside `read_github` after GitHub answered and stores its
  result on `GitHubFacts.setup` (not printed); `compute_setup(state)` builds the section from the profile, the
  working tree and those facts.
- Rationale: the dashboard caches `read_github` per branch for a minute (`scripts/factory_dashboard.py`,
  ADR-0062); facts carried on its result are cached with it, as `pulls` already is (US-45).
- Alternatives: a separate reader in `collect()` – would call `gh` on every dashboard tick.

## R2 Which `gh` answer decides each step

| Step | Call | done | todo | n/a | unknown |
|---|---|---|---|---|---|
| any | `gh repo view --json nameWithOwner,visibility` | – | – | – | the call fails: every GitHub step unknown |
| issue-types | `gh api graphql` `repository(owner,name){issueTypes(first:25){nodes{name isEnabled}}}` | the four enabled | one missing (named) | – | error |
| sync-list | product: `gh api repos/<core>/contents/.github/sync-products.json?ref=develop` (base64 JSON) | listed | not listed | core | no lock repository; error; unparsable file |
| sync-app | core: `gh variable list --json name`, `gh secret list --json name` | both names | a name missing | – | error (no admin) |
| sync-app | product: `gh run list --repo <core> --workflow product-sync.yml --limit 10 --json databaseId,status,conclusion`, then `gh run view <id> --repo <core> --json jobs` of the completed runs, newest first, at most 5, until a job `Sync <owner>/<repo>` is found | that job `success` | job not `success`, or no run has it ("dispatch a dry run") | – | no lock repository; error |
| actions-policy | `.github/workflows/*.yml` has a `pull_request_target` trigger (file read); then `gh api -H X-GitHub-Api-Version:2026-03-10 repos/<r>/actions/policies?has_parents=true` and `…/actions/policies/<id>` per active policy | a `restrict_action_events` rule allows `pull_request_target` | no such policy | no workflow on the trigger | error |
| rulesets | `gh api repos/<r>/rulesets?includes_parents=true`, then `repos/<r>/rulesets/<id>` per active branch ruleset | `main` and `develop` covered | none found and T-67 done | HTTP 403 or 404 (the plan has none, ADR-0089); none found while T-67 is pending | other error |
| jira | `external-tracker: jira` (profile); `gh api repos/<r>/environments/jira/deployment-branch-policies`, `gh secret list --env jira --json name` | both policies and `JIRA_TOKEN` | HTTP 404 (no Environment), a policy or the token missing | overlay off | other error |
| vscode | profile `agents` | – | – | no `copilot`; with `copilot` pending T-66 | – |

A ruleset covers a branch when its `conditions.ref_name.include` holds `~ALL`, `refs/heads/<branch>`, or
`~DEFAULT_BRANCH` for the default branch (`develop`), and its `exclude` does not name the branch.
The workflow trigger is found by a line `pull_request_target:` (or `- pull_request_target` / inside `on: [...]`)
outside comments – the same textual reading as other CI checks of workflow files.

## R3 How many calls

`repo view` 1, issue types 1, sync-list 1, sync-app core 2 / product 1 + at most 5, actions policies 1 + one per
active policy (products have 1), rulesets 1 + one per active branch ruleset (0 today), jira 2. A product today:
1 + 1 + 1 + 6 + 2 + 1 = 12 at most; core today: 1 + 1 + 2 + 1 + 2 = 7. The bound of SC-003: 13 (a product with
the Jira overlay) plus one call per active Actions policy and per active branch ruleset (review R1-5).

## R4 `agents` absent

`generator/factory/profile.py` reads an absent `agents` key as both tools (ADR-0087). The state follows it.
The grilling said "Claude only"; nothing changes today, because `vscode` is `n/a` until T-66 either way. The
handoff names this to the coordinator.

## R5 The marking key

`setup-not-applicable:` is a top-level mapping of the profile; `factory sync`'s profile reader
(`generator/factory/profile.py`) does not reject unknown top-level keys, so the key is safe without a change
there (no W4 signal of ADR-0074). The state command parses the block itself (standard library: lines
`  <id>: <reason>` under the key until the next unindented line; quotes stripped; a comment after `#` dropped).

## R6 Runbook sections

Runbooks for setup live in core (`docs/runbooks/…`, "Products link to this runbook; it lives only in core");
the field `runbook` is a path in core's repository with a GitHub anchor:
`issue-types.md#1-check`, `sync-app.md#4-add-a-product` (sync-list, product sync-app),
`sync-app.md#3-core-settings` (core sync-app), `product-sync.md#core-sync-on-a-public-repository`,
`jira-overlay.md#3-the-profile-and-the-environment`; rulesets and vscode point at ADR-0089 and ADR-0091 until
T-67 and T-66 add their sections.

## R7 The `next` entry and the installed wizard

`af-setup` is installed when one of `skills/af-setup/SKILL.md` (core's source), `.claude/skills/af-setup/SKILL.md`
or `.github/skills/af-setup/SKILL.md` (generated copies) exists. The entry is inserted after the leading alarms
on `develop`/`main` (step `no-feature`); on a work branch the gate is reported but `next` is the branch's own.

## R8 Brief and unknown

`Setup: <n> step(s) todo – first: <id> (<actor>): <reason> (<runbook>)` when a step is `todo`. When none is `todo`
and some are unknown, `Setup: unknown (<first reason>)` – only when GitHub answered: offline, the line
`GitHub: unavailable (offline)` already says it (like `Develop checks: unknown`). An unknown id in the marking
adds `Setup: setup-not-applicable names unknown step(s) …`.

## R9 Schema and readers

Schema 3. Readers: `dashboard/dashboard.schema.json` (`status.schema` const, `setup` in `required`),
`dashboard/src/domain/dashboard.ts` (`Status.schema: 3`, `setup` type), fixtures that carry a status document
(search `"schema": 2` under `dashboard/`), the CI Init smoke step. Products receive `factory_status.py` and
`status.md` together through product sync, so they move to schema 3 at once.
