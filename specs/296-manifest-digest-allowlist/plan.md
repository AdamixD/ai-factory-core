# Implementation Plan: The secret scan passes the file digests of the sync manifest

**Branch**: `fix/296-manifest-digest-allowlist` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Summary

gitleaks' `generic-api-key` reads the SHA-256 digests of `.factory/manifest.json` as API keys when the managed path contains `secret` or `token`, so every sync pull request fails `Secrets` (#296). Core now ships a managed `.gitleaks.toml` with one narrow allowlist (ADR-0067).

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path (`fix/`, `scripts/`, `stacks/`, `.github/`) |
| II. `docs/` living state | Pass – `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, ADR-0067 |
| III. Stable IDs | Pass – ADR-0067 |
| VI. `MUST` rules have checks | Pass – GR-SEC-001 keeps its check; the default rules stay on |

## Design

- `.gitleaks.toml` (root): `[extend] useDefault = true`; one `[[allowlists]]` with `condition = "AND"`, `targetRules = ["generic-api-key"]`, `paths = ['^\.factory/manifest\.json$']`, `regexTarget = "secret"`, `regexes = ['^[0-9a-f]{64}$']`.
- `stacks/common/stack.yaml`: managed `{from: .gitleaks.toml, to: .gitleaks.toml}`.
- `scripts/ci/scan_secrets.sh`: `--config=.gitleaks.toml`; missing file → `::error::` and exit 1.
- `scripts/tests/test_scan_secrets.sh` (stub): the argument and the missing-file case.
- `scripts/tests/test_gitleaks_config.sh` (real gitleaks, `GITLEAKS`): runs `scan_secrets.sh` in fresh repositories with core's configuration; secret-shaped values are assembled at run time.
- `.github/workflows/ci.yml`: the self-test uses `--config .gitleaks.toml` and runs the test (the product job stays core's job without the self-test, `scripts/tests/test_secrets_job.py`); `Init smoke` checks the file.
- Not changed: the pin, the managed product `ci.yml`, `.factory/factory.lock`.
