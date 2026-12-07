---
status: accepted
date: 2026-12-07
decision-date: 2026-12-07
deciders: Adam Dąbkowski
supersedes:
superseded-by:
---
# ADR-0067 Core ships a gitleaks allowlist limited to the file digests of the sync manifest

## Context and Problem Statement
ADR-0057 runs gitleaks with its default rules in CI `Secrets` of core and of every product,
and decides "no allowlist in core": a false positive gets a `.gitleaksignore` fingerprint in
the repository where it occurs.

The first sync of `v0.2.0` into formula-maker (PR AdamixD/ai-factory-formula-maker#57,
commit `b0cf0ce`) failed `Secrets` (#296). Product sync writes `.factory/manifest.json`, which
maps every managed path to the SHA-256 of its content (ADR-0021). Rule `generic-api-key`
reads a key that contains `secret` or `token` followed by a high-entropy value as an API key,
so five digests were findings: `scripts/ci/scan_secrets.sh`, `.claude/rules/af-secrets.md`,
`tokens.css` and two `*.tokens.json`. A fresh product from `factory init` has two of them in
its first commit. The finding is core's own output, in every product, on every sync that
changes one of those files. A `.gitleaksignore` fingerprint names the commit, so each sync
pull request of each product would need a new hand-made entry.

How does CI `Secrets` stop flagging the digests that core itself writes, without weakening
GR-SEC-001?

## Decision Drivers
- GR-SEC-001 stays a `MUST` with a check; the default rules stay on (ADR-0057)
- a sync pull request passes its checks without a hand edit (ADR-0064)
- the same configuration in core and in every product, owned by core
- the narrowest exception that removes the false positive

## Considered Options
1. A `.gitleaksignore` fingerprint per finding, in each product (ADR-0057 as it is)
2. A managed `.gitleaks.toml` with one allowlist: `.factory/manifest.json`, rule
   `generic-api-key`, a value of exactly 64 lowercase hex digits
3. Exclude `.factory/manifest.json` from the scan
4. Change the manifest format so that no key reads like a secret

## Decision Outcome
Chosen option: "2", because it removes the false positive for every product and sync while
every other value, in the manifest and elsewhere, is still scanned by every rule.

- `.gitleaks.toml` in the root of core extends the default rules (`useDefault = true`) with
  one allowlist whose conditions all hold together: the path `.factory/manifest.json`, the
  rule `generic-api-key` and the secret `^[0-9a-f]{64}$`. It carries nothing else.
- It is a managed file (`stacks/common/stack.yaml`): products receive it from `factory init`
  and from every sync; a product never edits it and requests a change in core.
- `scripts/ci/scan_secrets.sh` passes it with `--config` and fails when it is missing.
- `.factory/factory.lock` needs no entry: it holds the core commit under the key `commit`,
  which no rule flags.
- Replaces only the bullet "No allowlist in core" of ADR-0057. A false positive in a
  repository's own files is still silenced by a `.gitleaksignore` fingerprint there.

### Consequences
- Good: sync pull requests and new products pass `Secrets` with the default rules on.
- Good: one reviewed exception in core instead of one fingerprint per product and sync.
- Bad: a 64-hex `generic-api-key` match inside the manifest is not reported; the manifest is
  written by sync from file contents, so such a value is a digest, not a credential.
- Bad: one more managed file in the product root.

### Confirmation
- `scripts/tests/test_gitleaks_config.sh`, run by core CI `Secrets` with the pinned gitleaks:
  manifest digests of `secret` and `token` paths pass; the same lines in another file, a
  non-digest value in the manifest and a committed key fail.
- The self-test of core CI `Secrets` runs with the configuration and still finds a key.
- `scripts/tests/test_scan_secrets.sh` checks that the scan passes the configuration and
  fails without it; `Init smoke` checks that a new product has it.

## Pros and Cons of the Options

### 1. A `.gitleaksignore` fingerprint per finding
- Good: no change in core; each exception is visible where it occurs.
- Bad: a fingerprint names the commit, so every sync of every product needs new entries by
  hand, and the sync pull request is red until then.

### 2. A managed allowlist for manifest digests
- Good: narrow (one file, one rule, one value shape); travels with the sync.
- Bad: a configuration file that every product must keep unchanged.

### 3. Exclude the manifest from the scan
- Good: the simplest configuration.
- Bad: a real key pasted into the manifest would never be found.

### 4. Change the manifest format
- Good: no allowlist.
- Bad: a breaking change of the manifest (schema, sync, `Core sync`) for a scanner's
  heuristic, and a later rule may match the new shape.

## More Information
- Replaces, in part: ADR-0057's bullet "No allowlist in core"; the rest of ADR-0057 holds.
- Issue #296; PR AdamixD/ai-factory-formula-maker#57; ADR-0021, ADR-0057, ADR-0064;
  GR-SEC-001; gitleaks 8.30.1 configuration (`[extend]`, `[[allowlists]]` with `condition`,
  `targetRules`, `paths`, `regexTarget`, `regexes`):
  https://github.com/gitleaks/gitleaks/blob/v8.30.1/README.md, checked 2026-12-07.
