---
status: accepted
date: 2026-12-05
decision-date: 2026-12-05
deciders: Adam Dąbkowski
supersedes:
superseded-by:
refines: ADR-0010, ADR-0046
---
# ADR-0057 Secret leaks – push protection on public repositories ahead of a CI check that cites GR-SEC-001 and GR-SEC-002

## Context and Problem Statement
`policies/secrets` has two `MUST` rules: GR-SEC-001 (secret values are never committed) and
GR-SEC-002 (only `.env.example` is committed, every other `.env` stays ignored). Neither has
a check, which ADR-0020 lists as a known gap against constitution VI; ADR-0010 even names "a
secret in code blocks the merge" as its confirmation. The product templates do not ignore
`.env`, so the first `git add .` in a product commits one (#168).

Core and the pilot products are public (ADR-0046). A CI check on a pull request runs only
after the push, when a secret in a public repository has already leaked. GitHub secret
scanning with push protection refuses such a push, and it is free for public repositories,
but it is a repository setting rather than a check in CI, it is not available to private
repositories on GitHub Free, it knows only provider patterns, and a pusher can bypass it with
a reason. Secret scanning was off on core until 2026-12-05.

How are GR-SEC-001 and GR-SEC-002 enforced, in core and in products?

## Decision Drivers
- every `MUST` rule has an automated CI check that cites its ID (constitution VI, ADR-0010,
  ADR-0016)
- in a public repository, a pushed secret is already leaked
- the same check in core and in every product, private ones included
- no own secret detection code; pinned tools only (`docs/tech.md`)

## Considered Options
1. GitHub secret scanning and push protection only
2. A CI check only (gitleaks and a check of `.env` files)
3. Both: push protection on public repositories ahead of the CI check

## Decision Outcome
Chosen option: "3", because only the CI check satisfies constitution VI everywhere, and only
push protection stops a known key before it becomes public.

- **Layer before CI.** Every public repository of the factory has secret scanning and push
  protection enabled: core since 2026-12-05, a new public product in its bootstrap runbook. A
  private repository on GitHub Free has neither, so the CI check is its only layer; the
  bootstrap runbook says so.
  This adds a platform layer in front of L5 of ADR-0010; the six layers stay as they are.
- **CI check (L5).** The job `Secrets`, in core CI and in the managed product CI, scans the
  commits of the event with gitleaks (release binary pinned by version and SHA-256 in
  `docs/tech.md`; the pull request's commits, the pushed commits, or the whole history for a
  new branch or a manual run) and fails citing GR-SEC-001 with the value redacted. It then runs
  `scripts/ci/check_env_files.py` for GR-SEC-002: no tracked `.env` or `.env.*` except
  `.env.example`, `.env` ignored, and secret-looking variables of `.env.example` empty or
  `<placeholder>`.
- **No allowlist in core.** A false positive is silenced by a `.gitleaksignore` fingerprint in
  the repository where it occurs, reviewed like any change.

### Consequences
- Good: the last `MUST` rules of `policies/secrets` have checks; ADR-0010's confirmation holds.
- Good: in public repositories, known keys are refused before they leave the machine.
- Good: products get the job, the script and the `.gitignore` rules from `factory init`.
- Bad: one more pinned binary to upgrade by hand.
- Bad: the setting lives outside the repository; a drift (someone turns it off) is not seen
  by any check.
- Bad: gitleaks' default rules may flag test data; each repository handles its own false
  positives.

### Confirmation
- Core CI `Secrets` proves the scan on every run: it commits a key assembled at run time in a
  temporary repository and expects a finding without the key in the output.
- `scripts/tests/test_check_env_files.py` covers GR-SEC-002.
- `Init smoke` checks that a new product has the job and passes the `.env` check.
- `gh api repos/AdamixD/ai-factory-core --jq .security_and_analysis` shows secret scanning
  and push protection `enabled`.

## Pros and Cons of the Options

### 1. GitHub secret scanning and push protection only
- Good: blocks at push time, no CI cost, provider partners revoke found keys.
- Bad: not a CI check citing a rule ID; missing in private repositories on GitHub Free; only
  provider patterns; can be bypassed; nothing checks GR-SEC-002.

### 2. A CI check only
- Good: one mechanism for every repository, versioned with the code.
- Bad: in a public repository the secret is public before the check runs.

### 3. Both
- Good: prevention where it is free, a guarantee everywhere.
- Bad: two mechanisms; the setting is outside the repository.

## More Information
- Refines ADR-0010 (a platform layer ahead of L5) and ADR-0046 (what a public repository
  needs); supersedes nothing.
- Related: ADR-0016 ("Enforcement"), ADR-0020 (part 2 of vault F1.5), ADR-0022 (managed
  files); constitution VI; `policies/secrets` GR-SEC-001, GR-SEC-002; issue #168, spec
  `specs/168-secret-scanning/`.
- gitleaks 8.30.1 (MIT): https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1, checked
  2026-12-05; a full scan of core's history (479 commits) found nothing.
- GitHub secret scanning and push protection:
  https://docs.github.com/en/code-security/secret-scanning, checked 2026-12-05.
- Accepted by the maintainer on 2026-12-05 ("zrób to co rekomendujesz", in reply to "Czy akceptujesz
  core ADR-0057 (push protection + check Secrets)?" with "Akceptuję ADR-0057" recommended) after
  the decision merged as `proposed` in #172 (issue #168); acceptance recorded in issue #173.
