# Feature Specification: Secret scanning check for GR-SEC-001 and GR-SEC-002

**Feature Branch**: `feat/168-secret-scanning`

**Created**: 2026-12-05

**Status**: Draft

**Input**: Issue #168 (type Task): secret scanning check for GR-SEC-001 and GR-SEC-002, the
last `MUST` rules of core without a check (part 2 of vault task F1.5, ADR-0020). Grounded input
from `af-grilling` (2026-12-05). Cited: ADR-0010, ADR-0016, ADR-0020, ADR-0022, ADR-0046,
constitution VI, `policies/secrets/POLICY.md`.

## Clarifications

### Session 2026-12-05 (maintainer, grilling)

- Q: Is GitHub secret scanning enough on its own? → A: No. It is a repository setting, not a
  CI check that cites a rule ID (constitution VI, ADR-0016); private repositories on GitHub Free
  do not have it; push protection knows only provider patterns and can be bypassed with a
  reason. It is added as a layer before CI, because in a public repository a pushed secret
  has already leaked before any pull request check runs.
- Q: Which tool checks GR-SEC-001 in CI? → A: gitleaks 8.30.1, the release binary downloaded
  in the job and verified by its SHA-256, like the other pins of `docs/tech.md`.
- Q: What does the check scan? → A: The commits the event brings: `base..head` on a pull
  request, `before..sha` on a push (the whole history when `before` is all zeros), the whole
  history on a manual run. The history of core up to this change was scanned once as
  evidence (no leaks).
- Q: Core only, or products too? → A: Both. The policy is `scope: org`, `applies-to: always`.
  The job is in the managed product CI, the script is a managed file, and `Init smoke` checks
  that a new product has them.
- Q: Push protection where? → A: On every public repository: core has it since 2026-12-05
  (secret scanning and push protection enabled by the maintainer's decision); a new public
  product gets it in the bootstrap runbook. A private product decides on its own (ADR-0046).
- Q: How is GR-SEC-002 checked? → A: A standard-library script with three conditions: no
  tracked `.env` or `.env.*` file except `.env.example`, in any directory; `.env` is ignored
  by git; in a tracked `.env.example`, a variable whose name looks like a secret has an empty
  value or a `<placeholder>`. The product's root `.gitignore` (which also covers `web/`) and
  core's own ignore `.env*` except `.env.example`.
- Q: Which variable names look like a secret? → A: Names that contain, case-insensitively,
  `password`, `passwd`, `secret`, `token`, `api_key`, `apikey`, `authorization`, `cookie`,
  `credential` or `dsn`, or have `key` as a whole part between `_`, `-` or `.` (`STRIPE_KEY`,
  not `MONKEY`): the list of GR-LOG-003 plus the usual key, credential and connection-string names.
  Other variables (`PORT=8000`) may keep a default value.
- Q: Does this need an ADR? → A: Yes, a short new one (ADR-0057, `proposed`): push protection
  on public repositories as a layer before the CI check, and gitleaks as the CI check of
  GR-SEC-001/002. It refines ADR-0010 and ADR-0046 and supersedes nothing. The tool pin is in
  `docs/tech.md`.
- Q: How is the gitleaks job itself proven to work? → A: A self-test step in core CI builds a
  temporary repository with a key assembled at run time (no secret-shaped string is
  committed) and expects the scan to fail; no allowlist is needed.
- Q: Out of scope? → A: gitleaks in the `pre-push` hook; the `MUST` coverage script and the
  constitution VI amendment (#167, vault F2.1a); rotation (GR-SEC-003, a `SHOULD`).

### Session 2026-12-05 (clarify)

- The coverage scan found no critical ambiguity left after grilling; the grounded input's
  answers are not asked again (ADR-0019). Two details were settled from the repository: the
  product bootstrap runbook is `stacks/common/template/docs/runbooks/bootstrap.md` (it creates
  a private repository by default, so the push protection step applies when the maintainer
  makes the repository public, ADR-0046), and the stack's `web/.gitignore` is covered by the
  root pattern (FR-008).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A committed secret stops the pull request (Priority: P1)

An agent or a developer commits a real API key in code, config or a test and opens a pull
request in core or in a product. The check fails and names the file, the commit and the rule
`GR-SEC-001`, without printing the value; the merge train does not merge a red pull request.

**Why this priority**: GR-SEC-001 is a `MUST` rule without a check; ADR-0010's own
confirmation example ("a secret in code blocks the merge") is not true today.

**Independent Test**: the self-test step commits an assembled key to a temporary repository
and expects the scan to fail; the same scan on the pull request's commits passes.

**Acceptance Scenarios**:

1. **Given** a pull request whose commits add a provider key, **When** CI runs, **Then** the
   secrets job fails, names the file, the commit and `GR-SEC-001`, and the value is redacted.
2. **Given** a key added in one commit and removed in the next of the same pull request,
   **When** CI runs, **Then** the job still fails (the key stays in the history).
3. **Given** a pull request without secrets, **When** CI runs, **Then** the job passes.

---

### User Story 2 - A tracked `.env` file stops the pull request (Priority: P1)

An agent creates `web/.env.local` with real values and commits it, or writes a real password
into `.env.example`.

**Why this priority**: GR-SEC-002 is a `MUST` rule without a check, and the product templates
do not ignore `.env` today, so the first `git add .` in a product commits it.

**Independent Test**: unit tests of the script on temporary repositories.

**Acceptance Scenarios**:

1. **Given** a tracked `.env`, `.env.local` or `web/.env.production`, **When** the check runs,
   **Then** it fails, names the file and `GR-SEC-002`.
2. **Given** a repository whose `.gitignore` does not ignore `.env`, **When** the check runs,
   **Then** it fails and says what to add.
3. **Given** a tracked `.env.example` with `DB_PASSWORD=admin123`, **When** the check runs,
   **Then** it fails, names the file, the line and the variable, not the value.
4. **Given** `.env.example` with `DB_PASSWORD=`, `API_KEY=<set-me>` and `PORT=8000`, **When**
   the check runs, **Then** it passes.

---

### User Story 3 - A new product is protected from its first commit (Priority: P2)

`factory init` creates a product; the maintainer bootstraps it on GitHub.

**Why this priority**: without it, products would get the rules but not the checks until
product sync (F2.3).

**Independent Test**: `Init smoke` checks the files in a new product, and the product passes
its own secrets check.

**Acceptance Scenarios**:

1. **Given** a product created by `factory init`, **When** `Init smoke` runs, **Then** the
   product has the secrets job in its CI, the `.env` script, and a `.gitignore` that ignores
   `.env` but not `.env.example`, and the script passes in the product.
2. **Given** a new public product repository, **When** the maintainer follows the bootstrap
   runbook, **Then** secret scanning and push protection are enabled before the first push of
   work.

### Edge Cases

- A push to `develop` or `main` after a merge: the scan covers `before..sha`; a new branch
  (`before` all zeros) is scanned in full.
- A shallow checkout cannot resolve `base..head`: the job fetches the history it needs.
- A placeholder in `.env.example` written as `"<set-me>"` or `'<set-me>'` is a placeholder;
  a comment line or an empty line is ignored; `export NAME=value` is read as `NAME=value`.
- `.env.example` in a subdirectory (`web/.env.example`) is allowed and checked like the root one.
- Files named `.env.sample` or `.env.template` count as tracked `.env.*` files and fail: the
  policy allows only `.env.example`.
- A false positive of gitleaks: the product or core adds a `.gitleaksignore` entry for that
  finding, reviewed like any other change (no allowlist ships with core).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Core CI MUST have a job `Secrets` that scans the commits of the event with
  gitleaks 8.30.1 (pull request: base..head; push: before..sha, or the whole history for a new
  branch; manual run: the whole history), redacts values, and fails on a finding with a
  message that cites `GR-SEC-001`.
- **FR-002**: The job MUST download the pinned gitleaks release and verify its SHA-256 before
  running it; a checksum mismatch fails the job.
- **FR-003**: Core CI MUST prove the scan fails on a committed key: a step builds a temporary
  repository with a key assembled at run time and expects a finding.
- **FR-004**: `scripts/ci/check_env_files.py` (standard library only) MUST fail, citing
  `GR-SEC-002`, when (a) a tracked file is named `.env` or `.env.*` other than `.env.example`
  in any directory, (b) `git check-ignore` does not report `.env` in the repository root as
  ignored, or (c) a tracked `.env.example` assigns a non-empty value that is not a
  `<placeholder>` to a variable whose name looks like a secret (Clarifications: the listed
  words anywhere in the name, case-insensitively, or `key` as a whole part between
  `_`, `-` or `.`). Messages name the file, the line and the variable, never the value.
- **FR-005**: `scripts/tests/` MUST test every condition of FR-004, the allowed cases of
  User Story 2 scenario 4 and the edge cases, on temporary repositories.
- **FR-006**: The job `Secrets` MUST run the `.env` script after the scan, and core MUST pass
  both.
- **FR-007**: The managed product CI (`stacks/common/managed/ci.yml`) MUST have the same
  `Secrets` job (without the self-test), and `stacks/common/stack.yaml` MUST list
  `scripts/ci/check_env_files.py` as a managed file.
- **FR-008**: The product's root `.gitignore` (`stacks/common/template/.gitignore`) and core's
  own `.gitignore` MUST ignore `.env` and `.env.*` in every directory and keep `.env.example`
  (a root pattern without a slash also covers `web/`, so the stack's `web/.gitignore` needs
  no change).
- **FR-009**: Core CI `Init smoke` MUST check that a new product has the `Secrets` job and the
  script, and that the script passes in it.
- **FR-010**: The product bootstrap runbook (`stacks/common/template/docs/runbooks/bootstrap.md`)
  MUST enable secret scanning and push protection for
  a public product repository and MUST state that a private repository on GitHub Free has
  neither, so the CI job `Secrets` is its only check (ADR-0046).
- **FR-011**: A new ADR-0057 (`proposed`) MUST record push protection as a layer before the CI
  check on public repositories and the CI check of GR-SEC-001/002; `docs/tech.md` MUST pin
  gitleaks (version, checksum, source); `docs/structure.md` and `AGENTS.md` (Checks) MUST name
  the new script and job.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every `MUST` rule of `policies/secrets` is enforced by a CI check that names its
  rule ID; zero `MUST` rules of the domain remain without a check.
- **SC-002**: A committed key fails CI in 100% of the self-test runs, and the value never
  appears in the job log.
- **SC-003**: The new job adds under one minute to a pull request's CI.
- **SC-004**: A product created by `factory init` passes its own secrets check with no
  manual step.

## Assumptions

- The history of core (479 commits on 2026-12-05) has no finding with gitleaks 8.30.1
  defaults, as the manual scan of ADR-0046 found on 2026-12-02.
- The default gitleaks rules are enough; no core configuration file is needed.
- Secret scanning on core was enabled on 2026-12-05 through the repository settings; the
  change is not in the repository and is recorded in ADR-0057.
- Existing products (the pilot) get the job with product sync (F2.3) or by hand; this change
  does not edit them.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #168 | issue, 2026-12-05 | the scope and the done-when |
| `policies/secrets/POLICY.md` | GR-SEC-001, GR-SEC-002 | the rules the check enforces |
| ADR-0010 | layered guardrail enforcement | L5 CI; the confirmation example of a secret in code |
| ADR-0016 | enforcement | checks cite the rule ID |
| ADR-0020 | part 2 of F1.5 | the deferred secret scanning check |
| ADR-0022 | managed files | how products receive the job and the script |
| ADR-0046 | public core and pilots | why a pushed secret has already leaked; private products decide |
| https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1 | release 2026-03-21, checksums file | the pinned binary and its SHA-256 |
| https://docs.github.com/en/code-security/secret-scanning | 2026-12-05 | push protection and its availability for public repositories |
| vault `03 Research/Przeglądy/Audyt F1.5 generator factory sync v0 2026-12-05` | 2026-12-05 | the gap: GR-SEC-001/002 without a check |
