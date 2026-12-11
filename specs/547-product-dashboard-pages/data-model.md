# Data model: The product dashboard snapshot on GitHub Pages

No stored data. Two shapes the code produces.

## Publication decision (the snapshot job's step `decide`)

| Input | Source | Meaning |
|---|---|---|
| bundle | `.factory/dashboard/index.html` is a file | the installed release bundle (US-17) |
| event | `github.event_name` | `pull_request`, `push` or `workflow_dispatch` |
| ref | `github.ref` | the branch the run belongs to |
| private | `github.event.repository.private` | true for a private or internal repository |
| build type | `gh api repos/<repo>/pages --jq .build_type` | `workflow` when Pages builds from GitHub Actions |

Output `publish`: `true` only when bundle ∧ event ∈ {push, workflow_dispatch} ∧ ref =
`refs/heads/develop` ∧ ¬private ∧ build type = `workflow`. Checks run in the order of research R3
(bundle, pull request, private, branch, build type); the first "no" gives its notice of
[contracts/dashboard-workflow.md](contracts/dashboard-workflow.md) (a pull request gives none) and
ends the decision. The step exits 0 in every case.

## Setup step `pages` (one entry of `setup` in `factory_status.py --json`, schema 3)

Fields as every step (spec 513): `id` `pages`, `actor` `agent`, `check`, `runbook`
`docs/runbooks/product-sync.md#the-dashboard-on-pages`, `state` ∈ {`done`, `todo`, `n/a`, `null`},
`reason` (null when `done`).

State by precedence (the list's rule, ADR-0101):

1. marked in `setup-not-applicable` → `n/a`, the marking's reason;
2. no `.github/workflows/dashboard.yml` → `n/a`, local, no call;
3. GitHub not read (offline, the repository call failed) → `null` with the cause;
4. visibility not `PUBLIC` → `n/a` "a private repository never publishes to Pages (core ADR-0062)" (an
   internal one: "an internal repository …");
5. Pages site: 404 → `todo` "Pages is off"; `build_type` ≠ `workflow` → `todo` "Pages builds from a
   branch, not GitHub Actions";
6. environment `github-pages`: 404, no policy, or protected branches → `done`; custom policies
   without one matching `develop` → `todo` "the environment github-pages does not let develop
   deploy"; with one → `done`;
7. any other failure → `null` with the cause.

Position: after `rulesets`, before `jira`; the list then has eight entries.
