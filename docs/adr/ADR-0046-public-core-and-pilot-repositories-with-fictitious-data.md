---
status: accepted
date: 2026-12-02
decision-date: 2026-12-02
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0046 Public core and pilot repositories, with fictitious data only in the pilots

## Context and Problem Statement
`ai-factory-core` lived as a private repository on the personal account AdamixD
on GitHub Free (ADR-0002). Private repositories of that account share 2,000
GitHub Actions minutes a month. On 2026-12-02 the month's minutes ran out after
two days (2,001 minutes used): every job then failed with "The job was not
started because recent account payments have failed or your spending limit
needs to be increased". Each pull request runs the full CI, including `Init
smoke` and `Template smoke`, and review rounds, branch updates and reruns
repeat it; the pilot product repositories on the same account would share the
same quota.

The maintainer made the core repository public on 2026-12-02, after a scan of
its whole history (430 commits) found no secrets: no tokens of GitHub,
Anthropic, OpenAI, AWS or Google, no private keys, no assigned passwords or
tokens, no `.env`, `.pem` or `.key` files.

Which visibility do core and the pilot product repositories have, and what does
that change?

## Decision Drivers
- CI runs on every pull request without a monthly cap or a running cost.
- No secret and no real business data in a public repository.
- Core's process and skills are meant to be reused; nothing in them is
  confidential.
- The pilot products use fictitious source materials only (vault task F1.14).

## Considered Options
1. Public core and public pilot repositories with fictitious data only
2. Private repositories with a spending limit for Actions
3. Private repositories with a self-hosted runner on the maintainer's machine
4. Private repositories and wait for the monthly quota

## Decision Outcome
Chosen option: "1", because it removes the Actions cap at no cost, and neither
core nor the pilots hold anything confidential.

- **Core** is public from 2026-12-02.
- **Pilot product repositories** (`ai-factory-formula-maker` first, then the
  other pilots) are created public. They hold only fictitious materials: no real
  customer, supplier, recipe or personal data, in sources, fixtures or issues.
- **Real products** decide their visibility on their own; this ADR does not
  apply to them.
- **Secrets** stay out of every repository as before (`policies/secrets`,
  `af-intake` step 2); a repository is made public only after its whole history
  has been scanned.
- **ADR-0002** stated that the owner keeps the repository private; that premise
  no longer holds. Server-side branch protection and rulesets are now available
  to core; whether to enable them next to the merge train is a separate
  decision. The merge train stays the merge path until then.
- **Product bootstrap.** The product runbook (`docs/runbooks/bootstrap.md` of the
  product template, ADR-0042) still creates the repository with `--private`; it
  is changed in issue #127 to take the visibility from this ADR. Until then a
  pilot is created with `--public` by hand.

### Consequences
- Good: CI runs without a monthly cap or cost on GitHub-hosted runners.
- Good: core and the pilots can be read and reused by other teams.
- Bad: the code, the issues, the pull requests and the Actions logs are visible
  to everyone; anything committed by mistake is public at once.
- Bad: switching a repository back to private keeps public forks public and
  brings the quota back.
- Neutral: stars and watchers are erased at every change of visibility.

### Confirmation
- `gh repo view <repo> --json visibility` shows `PUBLIC` for core and each
  pilot repository.
- Review: no real business or personal data in a pilot's sources, fixtures or
  issues.

## Pros and Cons of the Options

### 1. Public repositories
- Good: no cap, no cost; server-side protection becomes available.
- Bad: everything is visible; history must be clean before the switch.

### 2. Private with a spending limit
- Good: nothing becomes visible.
- Bad: a running cost (about USD 0.008 per Linux minute; about 1,000 minutes on
  a busy day), and a hard stop whenever the limit is reached.

### 3. Private with a self-hosted runner
- Good: no cost, nothing visible.
- Bad: CI depends on one machine being on; every workflow changes its
  `runs-on`.

### 4. Wait for the quota
- Good: nothing to do.
- Bad: no merges and no pilot until the next month; the cap returns monthly.

## More Information
- Accepted by the maintainer on 2026-12-02 after the decision merged as
  `proposed` in #128 (issue #126); acceptance recorded in issue #131.
- Decision of the maintainer on 2026-12-02 ("zmieńmy na public"; pilots public
  with fictitious data); issue #126; vault task F3.8.
- GitHub documentation, setting repository visibility:
  https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
- Related: ADR-0002, ADR-0023, ADR-0042; follow-up issue #127 (bootstrap runbook).
- Revises the premise of ADR-0002; supersedes nothing.
