# Implementation Plan: Secret scanning check for GR-SEC-001 and GR-SEC-002

**Branch**: `feat/168-secret-scanning` | **Date**: 2026-12-05 | **Spec**: [spec.md](spec.md)

## Summary

A new CI job `Secrets` in core and in the managed product CI scans the commits of the event
with gitleaks 8.30.1 (GR-SEC-001) and runs a new standard-library check
`scripts/ci/check_env_files.py` (GR-SEC-002). Core CI also proves that the scan catches a
committed key. The product and core `.gitignore` ignore `.env*` except `.env.example`; the
product bootstrap runbook turns on push protection for a public repository; ADR-0057
(`proposed`) records the two layers.

## Technical Context

- gitleaks 8.30.1 (MIT, release 2026-03-21): `gitleaks_8.30.1_linux_x64.tar.gz`, SHA-256
  `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb` (from the release's
  `gitleaks_8.30.1_checksums.txt`). `gitleaks git --no-banner --redact --verbose
  --log-opts="<range>" .` exits 1 on a finding and prints file, line, commit and rule with the
  secret shown as `REDACTED`; checked locally on 2026-12-05 (darwin build of the same release):
  a key `AKIA` + 16 random characters of `[A-Z2-7]` is found (rule `aws-access-token`), the key
  never appears in the output, and an empty range passes.
- A full scan of core's history (479 commits) takes under a second and finds nothing.
- `actions/checkout` fetches one commit by default; the job sets `fetch-depth: 0` so that the
  range of a pull request (`base.sha..head.sha`) and of a push (`before..sha`) resolve. A
  `before` that is all zeros (a new branch) or not in the history scans the whole history.
- `git check-ignore -q --no-index <path>` reports whether a path is ignored, also when it does
  not exist or is tracked.
- Script conventions (as `check_sources.py`, `check_vectors.py`): standard library, root as an
  optional argument, `[ok] <name>` / `[FAIL] <name>` with `  - <error>` lines, exit 1 on errors;
  tests in `scripts/tests/test_<script>.py` run it as a subprocess on temporary repositories.

## Constitution Check

| Principle | Result |
|---|---|
| I. Spec Kit path | Pass – full path, this directory |
| II. `docs/` is the living state | Pass – `docs/tech.md`, `docs/structure.md`, `AGENTS.md`, ADR-0057 and the product template docs change in this pull request |
| IV. Spec Kit files untouched | Pass – no file installed by Spec Kit changes |
| VI. Guardrails are checks | Pass – the change closes the last two `MUST` rules of `policies/secrets` without a check; both checks cite their rule ID |
| VII. Decisions are recorded | Pass – ADR-0057 `proposed`; the maintainer sets its status |
| VIII. English | Pass |

## Design

1. **`scripts/ci/check_env_files.py`** (new, managed): `main(root=".")`.
   - Tracked files from `git ls-files -z`; a file whose base name is `.env` or starts with
     `.env.` and is not `.env.example` is an error: `<path>: GR-SEC-002 – only .env.example may
     be committed; remove it from git (git rm --cached) and keep it ignored`.
   - `git check-ignore -q --no-index .env` must exit 0; otherwise: `.gitignore: GR-SEC-002 –
     .env is not ignored; add ".env", ".env.*" and "!.env.example"`.
   - For every tracked `.env.example`: skip empty lines and `#` comments; drop a leading
     `export `; split at the first `=`; unquote a value in `"…"` or `'…'`, otherwise cut an
     inline ` #` comment and strip. A secret-looking name (lower-cased: contains `password`,
     `passwd`, `secret`, `token`, `api_key`, `apikey`, `authorization`, `cookie`, `credential`
     or `dsn`, or has `key` among its parts split on `_`, `-` and `.`) needs an empty value or
     `<…>`; otherwise `<path>:<line>: GR-SEC-002 – <NAME> needs an empty value or a
     <placeholder>` (the value is never printed).
   - Output `[ok] Env files` or `[FAIL] Env files` with the errors. Outside a git work tree:
     `[FAIL]` with the reason.
2. **`scripts/tests/test_check_env_files.py`** (new, red first): temporary repositories for
   each FR-004 condition, the allowed `.env.example` (empty, `<set-me>`, quoted placeholder,
   `PORT=8000`, comments, `export`), `web/.env.example`, `.env.sample` failing, `MONKEY=banana`
   passing, and the value never in the output.
3. **`.github/workflows/ci.yml`** job `secrets` (`name: Secrets`):
   - checkout with `fetch-depth: 0`;
   - install: `curl -fsSL` the release tarball to `$RUNNER_TEMP`, `sha256sum -c`, extract the
     binary;
   - "No secret in the commits of this event (GR-SEC-001)": `bash scripts/ci/scan_secrets.sh`
     (managed into products) with `GITLEAKS`, `EVENT`, `BASE_SHA`, `HEAD_SHA` and `BEFORE` in
     `env:`; the script chooses the range, scans, and on a finding prints
     `::error::GR-SEC-001 – a secret value is committed: revoke and rotate it first
     (GR-SEC-003), then remove it from the branch` and fails. `scripts/tests/test_scan_secrets.sh`
     tests the range of every event with a stub in place of gitleaks (review R1-1); the job
     `Shell scripts` runs it and ShellCheck covers the script;
   - "The scan catches a committed key (self-test)": the temporary repository of the
     Technical Context; fail when the scan passes or when the key appears in its output;
   - "Only .env.example is committed (GR-SEC-002)": `python3 scripts/ci/check_env_files.py`.
4. **`stacks/common/managed/ci.yml`**: the same job without the self-test step;
   **`stacks/common/stack.yaml`**: `scripts/ci/check_env_files.py` in `managed`.
   **`scripts/tests/test_secrets_job.py`** (standard library) keeps the two copies equal: the
   product's job is core's job without the self-test step, the pin is a version and a SHA-256,
   and both rule IDs are cited.
5. **`.gitignore`** (core) and **`stacks/common/template/.gitignore`**: a block
   `# Secrets (GR-SEC-002): only .env.example is committed` with `.env`, `.env.*`,
   `!.env.example`.
6. **`.github/workflows/ci.yml` Init smoke**: in "The product passes its own checks":
   `grep -q 'name: Secrets' .github/workflows/ci.yml` and
   `python3 scripts/ci/check_env_files.py`.
7. **`stacks/common/template/docs/runbooks/bootstrap.md`**: after step 2, "Secret scanning":
   for a public repository (ADR-0046) enable secret scanning and push protection with
   `gh api -X PATCH repos/<owner>/<repository>` (`security_and_analysis`); a private
   repository on GitHub Free has no secret scanning, and the CI job `Secrets` is its only
   check.
8. **ADR-0057** `docs/adr/ADR-0057-secret-leaks-push-protection-before-the-ci-check.md`
   (`proposed`, template of `af-adr`) and its index row in `docs/adr/README.md`: options
   (GitHub secret scanning only; CI check only; both), decision, consequences, confirmation
   (the self-test; core's setting enabled 2026-12-05); refines ADR-0010 and ADR-0046.
9. **Docs**: `docs/tech.md` (a table row "Secret scanning" and the gitleaks pin under
   "Pinned versions and upgrades": version, checksum, how to upgrade), `docs/structure.md`
   (`check_env_files.py` among the checks that run in products), `AGENTS.md` and the product
   template's `AGENTS.md` and `docs/tech.md` (Checks: `python3 scripts/ci/check_env_files.py`).
10. **Checks**: the script tests red then green; every check of `AGENTS.md`; ShellCheck-like
    review of the job's bash; a local run of the job's bash with the darwin binary on this
    branch (pull request range and full history).

## Risks

- A gitleaks default rule may flag an existing string in a product (a false positive): the
  product adds a `.gitleaksignore` fingerprint; core ships no allowlist (spec Edge Cases).
- GitHub's download of the release could change: the checksum pin fails closed, and the job
  says so.
- `generator/tests` or `scripts/tests` may assert the exact managed list or the Init smoke
  text; they run in step 10.
