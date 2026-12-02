---
status: accepted
date: 2026-11-28
decision-date: 2026-11-28
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0006 Branching strategy and feature numbering

## Context and Problem Statement
Every AI Factory repository (core and products) needs `main`, `feat/`, `fix/` and
the other usual branches. Constraints:
- many developers and agents work in parallel;
- Spec Kit's sequential numbering (`NNN`) is not reserved atomically (spec-kit#4270);
- Spec Kit's `git` extension supports `branch_template` with `{number}` and `{slug}`;
- the organisation's repositories use a `develop` branch.

## Decision Drivers
- production safety
- no number collisions
- consistency with the organisation's practice
- readable history and automatic versioning

## Considered Options
1. GitHub flow (`main` only) with a configurable base branch
2. `develop` + `main`
3. Spec Kit's sequential numbering `NNN-slug`
4. GitHub issue number `<type>/<issue>-<slug>`
5. Jira key `<type>/<KEY>-<slug>`

## Decision Outcome
Chosen options: "2" and "4".

Branches:

| Branch | From | Into | Merge |
|---|---|---|---|
| `main` | – | – | production; protected, pull requests only |
| `develop` | – | – | integration; protected, merge queue |
| `feat/<issue>-<slug>` | `develop` | `develop` | squash |
| `fix/<issue>-<slug>` | `develop` | `develop` | squash |
| `chore/`, `docs/`, `refactor/` | `develop` | `develop` | squash |
| `spike/<issue>-<slug>` | `develop` | never merged (only the decision lands: ADR or FR) | – |
| `sync/core-<version>` | `develop` | `develop` | squash (opened by the sync workflow, ADR-0005) |
| `hotfix/<issue>-<slug>` | `main` | first `develop`, then `main` (two pull requests from one branch) | squash |
| release | `develop` | `main` (release pull request) | merge commit, no squash; tag on `main` |

Names: `<type>/<issue>-<slug>`, where `<issue>` is the GitHub issue number. Spec
Kit's `git` extension gets `branch_template: "{type}/{number}-{slug}"`.

Commits:
- Conventional Commits with the issue number in the title, for example `feat: #123 summary`;
- commitlint in CI;
- automatic versioning from commits: semantic-release on `main`.

Branch protection: rulesets on `develop` and `main`, required checks, merge queue,
CODEOWNERS on files managed by core.

### Consequences
- Good: production is separated by a branch, consistent with the organisation.
- Good: issue numbers are unique by nature, so there are no collisions
  (spec-kit#4270), and spec, issue and pull request are linked.
- Good: the branch type tells the router whether to take the full path or the lean
  one (`fix/`, `chore/`).
- Bad: a hotfix needs two pull requests; missing the second makes `develop` and
  `main` diverge. Mitigation: a workflow that opens the pull request into `main`
  after the hotfix lands in `develop`, and a dashboard that flags open hotfixes.
- Bad: the release `develop → main` must be a merge commit; a squash creates a
  commit `develop` does not know and conflicts at the next release.
- Bad: a longer path than GitHub flow, so more conflicts with many agents.
  Mitigation: short branches and frequent releases.
- To verify in PoC F1.3: whether Spec Kit's scripts accept a type prefix in
  `branch_template` and whether the base branch can be `develop`.

### Confirmation
- PoC on core: two parallel features without `specs/` collisions.
- A hotfix passes through `develop` and `main` without divergence: after a release
  `git log main..develop` does not contain the hotfix.
- commitlint in CI.

## Pros and Cons of the Options

### 1. GitHub flow with a configurable base (agent's recommendation, rejected)
- Good: short path; safety from checks, merge queue and deployment environments
  with approval.
- Bad: does not match the organisation's practice (`develop`).

### 2. `develop` + `main` (owner's choice)
- Good: explicit production branch, consistent with the organisation.
- Bad: back-merges, two pull requests per hotfix, merge commit per release.

### 3. Spec Kit sequential numbering
- Bad: collisions with many developers (spec-kit#4270).

### 4. GitHub issues
- Good: native integration with GitHub Projects and Spec Kit `taskstoissues`.

### 5. Jira
- Bad: needs community extensions and a dashboard integration with Jira.

## More Information
- Migrated from vault:ADR-0005 (accepted 2026-11-28, four separate decisions;
  summarised in ADR-0001). The branch model is the owner's choice against the
  agent's recommendation (option 1).
- Later decisions that refine this one without rewriting it:
  - branch protection and merge queue: replaced by ADR-0002 (convention and merge
    train on GitHub Free);
  - `branch_template`: not used; branches and spec directories come from the core
    extension (ADR-0004), as found in PoC F1.3.
  - the path of `fix/`: ADR-0019 decides the path by changed paths; ADR-0034
    (accepted 2026-12-01) replaces the consequence that `fix/` takes the lean
    path: a defect takes the full path with a short defect spec;
  - commitlint in CI: replaced by the check `Commit messages`
    (`scripts/ci/check_commits.py`, ADR-0018), also in Confirmation;
  - semantic-release on `main`: deferred until core has releases (ADR-0018,
    `docs/roadmap.md`);
  - `sync/core-<version>`: no check skips a `sync/` branch until product sync
    (F2.3; note in ADR-0019, issue #96).
- Related: ADR-0009 (AI attribution in commits).
