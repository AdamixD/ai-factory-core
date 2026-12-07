# Feature Specification: The secret scan passes the file digests of the sync manifest

**Feature Branch**: `fix/296-manifest-digest-allowlist`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Bug #296 (first sync of `v0.2.0` into formula-maker, PR AdamixD/ai-factory-formula-maker#57, commit `b0cf0ce`; GR-SEC-001, ADR-0057, ADR-0021, ADR-0064).

## Clarifications

### Session 2026-12-07

- Q: Where does the allowlist live? → A: in a managed `.gitleaks.toml` in the root of core and
  of every product; `scripts/ci/scan_secrets.sh` passes it with `--config` and fails without
  it. gitleaks also reads `.gitleaks.toml` of the scanned directory on its own, so a product
  whose `scan_secrets.sh` is still from `v0.2.0` uses it as soon as the file is there.
- Q: How narrow? → A: all of: path `.factory/manifest.json`, rule `generic-api-key`, secret
  `^[0-9a-f]{64}$`. Default rules stay on; any other value in the manifest is scanned.
- Q: `.factory/factory.lock`? → A: no entry: it holds the core commit (40 hex) under the key
  `commit`, which no rule flags (checked on `b0cf0ce`).
- Q: ADR-0057 says "no allowlist in core"? → A: a fingerprint in `.gitleaksignore` names the
  commit, so every sync of every product would need one; ADR-0067 (proposed) replaces only
  that bullet.
- Q: How does formula-maker#57 get the fix without a release? → A: a follow-up commit on its
  sync branch adds `.gitleaks.toml`, byte-identical to core's: the old script reads it, and
  the next sync finds the file equal to core's content and takes it over without a conflict.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A sync pull request passes `Secrets` (Priority: P1)

**Why this priority**: every sync pull request into every product is red (#296).

**Independent Test**: `GITLEAKS=<gitleaks 8.30.1> bash scripts/tests/test_gitleaks_config.sh` passes.

**Acceptance Scenarios**:

1. **Given** a commit of `.factory/manifest.json` whose paths contain `secret` or `token`, **When** `scan_secrets.sh` runs, **Then** it passes.
2. **Given** the same lines in another file, a non-digest value in the manifest, or a committed key, **When** the scan runs, **Then** it fails and the key is not printed.

### User Story 2 - Products receive the configuration (Priority: P1)

**Independent Test**: `Init smoke` finds `.gitleaks.toml` in a new product.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `.gitleaks.toml` extends the default rules with one allowlist: path `.factory/manifest.json`, rule `generic-api-key`, secret of 64 lowercase hex digits, all together.
- **FR-002**: `.gitleaks.toml` is a managed file of `stacks/common/stack.yaml`.
- **FR-003**: `scripts/ci/scan_secrets.sh` passes `--config=.gitleaks.toml` and fails with an error naming the file when it is missing.
- **FR-004**: core CI `Secrets` runs its self-test with the configuration, and the self-test runs `scripts/tests/test_gitleaks_config.sh`.
- **FR-005**: `docs/tech.md`, `docs/structure.md`, `AGENTS.md` and ADR-0067 describe the allowlist.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `scripts/tests/test_gitleaks_config.sh` and `scripts/tests/test_scan_secrets.sh` pass; the self-test still finds a key.
- **SC-002**: gitleaks 8.30.1 with `.gitleaks.toml` finds nothing in `b0cf0ce` of formula-maker (5 findings without it).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Issue #296 | body, 2026-12-07 | the failure and the expected outcome |
| formula-maker PR #57 | commit `b0cf0ce`, `.factory/manifest.json`; local gitleaks 8.30.1 scan of `b0cf0ce~1..b0cf0ce`, 2026-12-07: 5 findings of `generic-api-key` without `.gitleaks.toml`, none with it (`--config .gitleaks.toml`) | the failure and SC-002 |
| gitleaks | [README v8.30.1](https://github.com/gitleaks/gitleaks/blob/v8.30.1/README.md), configuration and `[[allowlists]]`, checked 2026-12-07 | `useDefault`, `condition`, `targetRules`, `regexTarget`, the lookup of `.gitleaks.toml` |
