---
status: accepted
date: 2026-12-06
decision-date: 2026-12-06
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0061 CI on GitHub-hosted runners while repositories are public, a self-hosted runner for private ones, and CI that skips only what a change cannot affect

## Context and Problem Statement
ADR-0046 made core and the pilot repositories public after the account's 2,000
private Actions minutes ran out in two days. The maintainer wants private
repositories back eventually and CI that is free or cheap, without losing
verification (issue #135, roadmap T-07).

Facts (GitHub documentation, read 2026-12-06):
- Standard GitHub-hosted runners in public repositories and self-hosted runners
  are free; private repositories draw an included amount and then pay per minute:
  GitHub Free USD 12 a month, GitHub Pro USD 18, Linux 2-core USD 0.006 per
  minute (about 2,000 and 3,000 minutes). No per-minute charge for self-hosted
  runners is listed today.
- The standard Linux runner has 4 CPUs and 16 GB in a public repository and
  2 CPUs and 8 GB in a private one; GitHub Free runs up to 20 jobs at once.
- On GitHub Free, Pages is available in public repositories only; protected
  branches in private repositories need GitHub Pro or higher.

Measurement (2026-12-01 to 2026-12-05, billing API and job times): 5,098 Linux
minutes in five days, net USD 0 because the repositories are public. About two
thirds were two container jobs – core's `Template smoke` (8.9 min on average)
and a product's `react: Web` (16.7 min) – much of it in waves of
`workflow_dispatch` reruns while fixing tests and baselines; about a third was
the rounding of some 2,100 jobs shorter than two minutes to a full minute each.
Documentation-only pull requests (ADR acceptance, roadmap moves, acceptance
records) ran the full heavy jobs twice: on the pull request and again on the
push to `develop` after the merge (#164).

The maintainer's machine is an Apple M1 Mac with Docker. `ci.yml` and the
managed product workflow run the Playwright container pinned by digest for
`linux/amd64`.

Where does CI run while the repositories are public and once one is private,
what may it cost, and which CI work may a change skip without losing
verification?

## Decision Drivers
- No loss of verification: the same tests, states, axe checks and screenshot
  thresholds on every change that can affect them.
- Fast feedback for the maintainer and, in the closing pilot, two developers.
- No running cost during the pilot; a hard cost limit afterwards.
- Pixel-identical visual baselines (`linux/amd64` container).
- A runner never executes code from forks of a public repository.

## Considered Options
1. Public repositories until the pilot ends, GitHub-hosted runners, local
   iteration in Docker; for private repositories light jobs on GitHub-hosted
   runners within the included amount and heavy container jobs on a
   self-hosted Linux amd64 runner on a small VPS
2. The maintainer's Mac as a self-hosted runner now
3. Private repositories on GitHub-hosted runners only, on a paid plan or
   pay-as-you-go
4. Private repositories on a third-party runner provider

## Decision Outcome
Chosen option: "1", because public repositories give the fastest CI (4 CPUs, 20
parallel jobs) at no cost while the pilot holds only fictitious data, and the
private set-up keeps the heavy jobs off metered minutes without running them in
emulation on a laptop.

**Visibility and plan.** Core and every pilot product repository, the closing
pilot `ai-factory-blade-maker` included, stay public with fictitious data until
the pilot ends (stage KM5), extending ADR-0046, which set no end date. The account stays on GitHub
Free. Plan and visibility come back to a decision with the first repository
that must be private.

**While a repository is public.** CI runs on standard GitHub-hosted runners.
Fixing iterations and visual baselines run locally in Docker on the developer's
machine (`npm run e2e:update`, issue #134), not in waves of `workflow_dispatch`
in CI.

**When a repository is private.**
- Light jobs run on GitHub-hosted runners within the account's included amount.
- The budget for Actions above the included amount is USD 0: when it is used up,
  hosted jobs stop instead of being charged.
- Heavy container jobs (core's `Template smoke`, a product's `Web`) run on a
  self-hosted Linux amd64 runner on a small VPS, ephemeral or with container
  jobs, so every job starts clean.
- The maintainer's Mac is not a CI runner: one job at a time, the `linux/amd64`
  container in emulation, and sleep.
- A self-hosted runner never serves a public repository.

**CI that skips only what a change cannot affect.** Applied in core's CI and in
the managed product workflows (roadmap T-08, T-09):
1. A pull request in core that changes only `docs/**`, `specs/**` or the root
   `README.md` skips `Init smoke` and `Template smoke`: the generator builds
   products from `stacks/`, `skills/`, `policies/`, `speckit/`, `agents/`,
   `design/` and the managed files that `stacks/*/stack.yaml` lists (from
   `scripts/` and `.claude/`), never from core's `docs/`. The light checks (Document IDs,
   Roadmap, Commit messages, Base is current, Secrets and the rest) still run.
2. A change in core limited to `skills/**`, `policies/**`, `speckit/**` or
   `agents/**` runs `Init smoke` and skips `Template smoke`; `Template smoke`
   runs on changes to `stacks/react/**`, `stacks/common/**`, `generator/**`,
   `design/**` and the workflow files.
3. A product pull request that changes only documentation skips the end-to-end
   work of `Web` (#164); `contracts/**`, `docs/data-model.md` and
   `docs/generated/**` are not documentation for this rule.
4. A push to `develop` after a merge through the merge train skips the heavy
   jobs: the train merges only a branch that is up to date with its base and
   green, so the squash commit's tree is the tree already tested. The full CI
   runs nightly on `develop`, on release pull requests and on `main`.
5. Iterations and baselines run locally (above), not through `workflow_dispatch`.
6. `review.yml` does not run a second time for an edit of the pull request
   description that leaves its review line (`Review: round <n> at <sha>,
   verdict <verdict>`) unchanged; an edit that changes that line still re-runs
   `Review record` (FR-30).

Every skip is decided inside the job, never by `paths:` under `on:`: the job
reports its check as passed with a notice naming the rule, so the merge train
(`scripts/merge-pr.sh` waits for every check of the commit) never waits for a
check that did not start. The path lists live in one place with a test; a path
in no list means the full CI. Also allowed: `concurrency` with
`cancel-in-progress` on pull requests, dependency caches, and merging the
sub-two-minute jobs into one job that reports each step. Never allowed: fewer
tests, states or axe checks, looser screenshot thresholds, or end-to-end tests
only at night.

### Consequences
- Good: CI stays free and at the fastest runner size until the pilot ends.
- Good: ADR acceptance, roadmap and other documentation pull requests merge in
  minutes instead of waiting about 10–35 minutes for jobs they cannot affect.
- Good: the private set-up has a hard cost limit and no emulated pixels.
- Bad: everything in the pilot repositories stays visible (ADR-0046).
- Bad: path lists can drift from what the generator reads; the test and the
  rule "unknown path, full CI" limit that, and the nightly full run catches the
  rest within a day.
- Bad: a private repository needs a VPS to be run and kept up to date.
- Neutral: the GitHub plan is decided again with the first private repository.

### Confirmation
- `gh repo view <repo> --json visibility` shows `PUBLIC` for core and each pilot
  repository until KM5.
- T-08 and T-09 add the skip rules with a test of the path lists; a
  documentation-only pull request shows the heavy checks passed with the skip
  notice in under a minute, and a change under `stacks/react/` runs them in full.
- Review of every change to `.github/workflows/`: no `paths:` filter under `on:`
  for a check the merge train waits for, no fewer tests or looser thresholds.
- When a repository turns private: its workflows run the heavy jobs on the
  self-hosted runner and the account's Actions budget is USD 0.

## Pros and Cons of the Options

### 1. Public now; for private, hosted light jobs and a VPS runner for heavy jobs
- Good: free and fastest now; bounded cost later; native `linux/amd64`.
- Good: local Docker shortens the fixing loop from minutes per push to seconds.
- Bad: a VPS to maintain once a repository is private.

### 2. The Mac as a self-hosted runner now
- Good: no new machine.
- Bad: one job at a time and `linux/amd64` in emulation make a pull request's
  CI slower than hosted runners; the Mac sleeps and runs the agents.
- Bad: on a public repository, code from pull requests (forks included) would
  run with Docker access on the maintainer's machine; no gain, public minutes
  are free.

### 3. Private on GitHub-hosted runners only
- Good: least set-up.
- Bad: 2 CPUs instead of 4; the included amount lasts about two to four days at
  the measured rate; about USD 80–180 a month above it before trimming.

### 4. A third-party runner provider
- Good: cheaper minutes than GitHub's.
- Bad: private code with a third party; prices and trust to compare at the
  time; adds a vendor for one maintainer.

## More Information
- Accepted by the maintainer on 2026-12-06 ("Akceptuję wszystko") after the decision
  merged as `proposed` in #220 (issue #135); acceptance recorded in issue #221.
- Decided by the maintainer on 2026-12-06 in the epic-level grilling of US-14
  and T-07 (issue #135): visibility public until KM5, plan Free, budget USD 0,
  "Tak" to option 1 after a comparison of where the work is fastest, and all
  six skip rules ("Tak, wszystkie sześć").
- GitHub documentation (read 2026-12-06):
  https://docs.github.com/en/billing/concepts/product-billing/github-actions,
  https://docs.github.com/en/actions/reference/runners/github-hosted-runners,
  https://docs.github.com/en/actions/reference/limits,
  https://docs.github.com/en/get-started/learning-about-github/githubs-plans.
- TODO: whether rulesets are available for private repositories on GitHub Free
  was not checked; it matters only when a repository turns private.
- Extends ADR-0046 (visibility until KM5, the private set-up); supersedes
  nothing. Related: ADR-0021 (merge train), ADR-0037 and ADR-0053 (visual
  baselines), ADR-0042, ADR-0062 (dashboard, Pages only for public
  repositories); roadmap T-07, T-08, T-09; issues #134, #164, #202.
- Measurement and the earlier analysis: the maintainer's design vault, review
  notes of 2026-12-03 and 2026-12-05.
