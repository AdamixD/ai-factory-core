---
status: accepted
date: 2026-12-09
decision-date: 2026-12-09
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines:
---
# ADR-0078 Jira is an overlay that mirrors develop and main, written by one deterministic bot with a platform account

## Context and Problem Statement
Teams in the organisation plan their work in Jira. AI Factory plans and does its work in GitHub:
the roadmap (`docs/roadmap.md`, ADR-0044), typed issues (ADR-0040, ADR-0043), branches and pull
requests into `develop` and `main` through the merge train (ADR-0002). Teams need to see the state
of the work in Jira and to hand work over from Jira, without changing the AI Factory process and
without a second source of truth. The Jira project is available without Jira administrator or
project administrator rights. Core and the pilot repositories are public with fictitious data
(ADR-0046) and run CI on GitHub-hosted runners (ADR-0061).

How does a repository connect to a Jira project?

## Decision Drivers
- the AI Factory process, CI and the merge train must not depend on Jira
- one source of truth: the repository (`develop`, `main`); Jira only mirrors it
- no standing administrator rights in Jira
- the least configuration in a product repository

## Considered Options
1. Overlay: one deterministic bot `tracker-sync` in GitHub Actions is the only writer to Jira; it
   projects `develop` and `main`; a repository turns it on in `.factory/factory.yaml`
2. Agents write to Jira through an MCP server during their sessions
3. Jira as the source of truth: backlog and states in Jira, the repository reads them

## Decision Outcome
Chosen option: "1", because it is the only one that leaves the process unchanged and adds no
second source of truth.

- **Profile.** `.factory/factory.yaml` gets `external-tracker: none | jira` (default `none`) and a
  block `jira:` with `site` (for example `https://example.atlassian.net`), `project` (a project
  key) and `label` (the repository's exact Jira label, for example `af-invoices`; ADR-0079).
- **One writer.** The bot `tracker-sync` is a script without an LLM that never commits. It runs
  in one workflow with one `concurrency` group, in the modes `project` (projection after a push to
  `develop` or `main`), `full` (every registered ticket) and `bootstrap` (checks the Jira project),
  and has a dry-run. It runs on a schedule in working hours and when the router dispatches it
  ("check Jira").
- **No Jira in the process.** CI and the merge train never call Jira. Agents in the chat read Jira
  only, with a personal local token `JIRA_READ_TOKEN`.
- **Platform account.** The bot writes as an Atlassian service account "AI Factory": the
  organisation administrator creates it and the project administrator adds it to the project, the
  only steps that need an administrator. Its API token, scoped to Jira only, is the secret
  `JIRA_TOKEN` of the GitHub Environment `jira`, available only to `develop` and `main`. A
  personal token is a fallback for a short trial only.
- **Ordinary permissions only.** The bot uses what an ordinary project member has: browse, create,
  edit, transition, link and comment. Everything that would need an administrator (an issue type,
  a field, resolutions, versions, workflow rules) has a replacement (ADR-0079, ADR-0081).
- **Bootstrap.** Mode `bootstrap` checks the states per issue type, the hierarchy level of the
  types, the account's permissions, the resolutions, the link type "relates to" and the token's
  scope; on any gap it stops and lists the gaps.
- **Contract.** The bot is tested against a fake Jira and by a contract test against the Jira
  Cloud REST API's OpenAPI description, pinned in core.

### Consequences
- Good: the AI Factory process is unchanged; a Jira outage blocks no work; a repository without
  Jira pays nothing (`none`).
- Good: the platform account takes no paid seat and does not depend on a person.
- Bad: Jira shows the state with a delay (the schedule or "check Jira").
- Bad: a new part of core to maintain: the bot and its contract tests against the Jira API.

### Confirmation
- `bootstrap` on a trial Jira project passes without gaps (roadmap T-50).
- Two weeks of projection without manual fixes and without duplicate tickets (T-50).
- A test greps the CI and merge train workflows and scripts: no call to Jira.

## Pros and Cons of the Options

### 1. Overlay
- Good: one deterministic writer, testable against a fake Jira.
- Good: works without administrator rights.
- Bad: the projection is delayed.

### 2. Agents through MCP
- Good: immediate updates.
- Bad: many writers, an LLM decides states, races, and every session depends on Jira being up.

### 3. Jira as the source of truth
- Good: teams work in a tool they know.
- Bad: changes the AI Factory process (roadmap, gates, specs) and splits the truth between two
  systems.

## More Information
- Related: FR-49 (CR-015), ADR-0002, ADR-0040, ADR-0044, ADR-0046, ADR-0061, ADR-0079, ADR-0080,
  ADR-0081, ADR-0082; roadmap E8 (US-34, US-35, US-36, T-50).
- Migrated from vault:ADR-0032 (accepted in the vault on 2026-12-09), after six review rounds of
  the external tracker strategy in the design vault.
