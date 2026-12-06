# Feature Specification: MUST coverage per layer and the amendment of constitution principle VI

**Feature Branch**: `chore/167-must-coverage`

**Created**: 2026-12-06

**Status**: Draft

**Input**: Issue #167 (type Task, T-04 of core's roadmap, epic E3 #183). Implements "Coverage
evidence" and the constitution VI amendment of ADR-0058 (accepted 2026-12-05), the `MUST` coverage
script of ADR-0016 ("Enforcement") deferred by ADR-0020 (part 2 of F1.5).

## Clarifications

### Session 2026-12-06 (maintainer, decisions left open by #167 and ADR-0058)

- Q: GR-LOG-001..003 in stack `react` (a browser application without a logger or a log
  aggregator): a logger in the template or a narrower scope? → A: The whole logging policy gets
  `scope: provides:api` (ADR-0047 capability): it applies to products with a backend.
- Q: GR-GIT-003 (branch name) and GR-GIT-004 (`develop` and `main` only through a pull request)
  have no CI check in core or in products. → A: Add both checks in this task: the branch name in
  job `Commit messages`, and a check on a push to `develop` or `main` that every pushed commit
  came from a merged pull request; in core and in the managed product workflow.
- Q: The per-rule scope of GR-ERR-003 and GR-ERR-004 (free text ``type `service` ``)? → A: The
  selector `provides:api`. The generator's filtering by the note stays with US-08 (#186).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A MUST rule without a check fails CI (Priority: P1)

A maintainer adds or scopes a `MUST` rule in `policies/`, or a stack package is added (US-04,
stack `fastapi`), and no check in a layer where the rule applies cites its ID.

**Why this priority**: constitution VI says a `MUST` is guaranteed by a check; until now nothing
verified it, and the pilot showed 11 of 13 `MUST` rules without a check citing the ID (ADR-0058).

**Independent Test**: `scripts/tests/test_check_must_coverage.py`; CI step `MUST coverage` on core.

**Acceptance Scenarios**:

1. **Given** a `MUST` rule that applies to a stack package, **When** no CI step of the package's
   managed workflows and no test of its template is named with the ID, **Then** the script fails
   and names the rule and the layer.
2. **Given** a comment `# GR-ERR-001` next to a lint rule, **When** the script runs, **Then** the
   comment is not evidence and the rule is reported as uncovered.
3. **Given** a CI step `… (GR-SEC-001)` or a test `GR-ERR-001: …`, **When** the script runs,
   **Then** the rule is covered in that layer.
4. **Given** a duplicate rule ID or a scope note outside the selector grammar, **When** the script
   runs, **Then** it fails.
5. **Given** a check named with an ID no policy defines, **When** the script runs, **Then** it
   fails (a stale citation).

### User Story 2 - The branch name and the way changes reach develop and main are checked (Priority: P1)

**Why this priority**: GR-GIT-003 and GR-GIT-004 are `MUST` rules with no check; the coverage
script would fail on core and on every product without them.

**Independent Test**: `scripts/tests/test_check_commits.sh`, `scripts/tests/test_check_pushed_via_pr.py`.

**Acceptance Scenarios**:

1. **Given** a pull request from `feature/042_Formula-Versions`, **When** `Commit messages` runs,
   **Then** it fails citing GR-GIT-003; `feat/42-formula-versions`, the release-prep branch
   `chore/204-release-v0.2.0` and the release pull request from `develop` into `main` pass.
2. **Given** a push to `develop` or `main` whose first-parent commits each belong to a merged pull
   request into that branch, **When** CI runs, **Then** job `Through a pull request` passes.
3. **Given** a commit pushed directly, **When** CI runs, **Then** the job fails citing GR-GIT-004
   and naming the commit.
4. **Given** a push that rewrites `develop` or `main` (the previous tip is not an ancestor of the
   pushed one), **When** CI runs, **Then** the job fails citing GR-GIT-004: a rewrite is a change
   that no pull request merged.
5. **Given** the first push of a new repository (no previous commit), **When** CI runs, **Then**
   the job passes with a notice naming the bootstrap exception of GR-GIT-004.

### User Story 3 - Stack `react` proves the error rules by ID (Priority: P1)

**Independent Test**: `stacks/react/template/eslint.rules.test.ts` in `Template smoke`.

**Acceptance Scenarios**:

1. **Given** the template's ESLint configuration, **When** the tests run, **Then** test
   `GR-ERR-001 …` proves that `no-empty` is an error for an empty `catch` in the effective
   configuration and reports one, and test `GR-ERR-002 …` the same for `preserve-caught-error`
   with `requireCatchParameter`.

### Edge Cases

- A rule whose policy is `always` applies to core (when its scope selects `kind:core`) and to the
  common layer; a file-class rule applies to each stack package whose classes, with the common
  layer's, meet the policy's classes and whose capabilities and name the scopes select.
- A `type:<name>` selector cannot be decided per stack: the rule applies to every stack.
- A policy whose classes are only common-layer classes (`contract`, `data`) applies to the common
  layer.
- The GitHub API does not yet list the pull request of a commit just merged: the push check retries
  before it fails.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/ci/check_must_coverage.py` MUST load the policies with the generator's
  parser (unique IDs), read each rule's scope note with the selector grammar, and fail on every
  `MUST` rule without a check named with its ID in a layer where it applies (core, common layer,
  each stack package), and on a check that names an unknown ID.
- **FR-002**: evidence MUST be only a CI step `name:` in the layer's workflows or a test name
  (Python `def test_…`/`class` without a skip decorator on it or an enclosing class, the title
  of a TypeScript `it`/`test`/`describe` call in code without `.skip`, `.todo` or `.fails`) in
  the layer's tests;
  comments, strings and skipped tests MUST NOT count.
- **FR-003**: core `ci.yml` MUST run the script and its tests (step `MUST coverage`).
- **FR-004**: `scripts/ci/check_commits.py` MUST check the pull request branch name
  (`--head-branch`, GR-GIT-003) in core and in products.
- **FR-005**: a new `scripts/ci/check_pushed_via_pr.py` MUST fail a push to `develop` or `main`
  whose first-parent commits are not all merge results of pull requests into that branch, or
  that rewrites the branch (GR-GIT-004), skip the first push of a repository, run in core and, managed, in products.
- **FR-006**: the CI steps that already enforce GR-GIT-001 and GR-GIT-005 MUST cite the IDs.
- **FR-007**: stack `react` MUST state `no-empty` and `preserve-caught-error` in
  `eslint.config.js` and prove them with tests named GR-ERR-001 and GR-ERR-002.
- **FR-008**: constitution VI MUST state the amended rule (MINOR, Sync Impact Report, follow-up
  removed); the product constitution template MUST be checked.
- **FR-009**: `policies/logging` MUST get `scope: provides:api`; GR-ERR-003/004 the note
  `(scope: provides:api)`; GR-GIT-003 MUST allow a version's dots in the slug.
- **FR-010**: `docs/tech.md`, `docs/structure.md`, `stacks/README.md` and the roadmap row of T-04
  MUST reflect the change.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: the coverage script passes on core with the `react` stack; its tests show it fails on
  a `MUST` without a check and accepts no comment (ADR-0058 Confirmation).
- **SC-002**: the first push to `develop` after the merge shows job `Through a pull request` green.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | session 2026-12-06: "Cała polityka: provides:api", "Dodać oba checki w T-04", "provides:api" | the three clarifications |
| ADR-0058, ADR-0016, ADR-0047, ADR-0020 | `docs/adr/` | coverage evidence, enforcement, capabilities, deferral |
| #167, #186 | issues | the task; per-rule filtering left to US-08 |
| GitHub REST API "List pull requests associated with a commit" | https://docs.github.com/en/rest/commits/commits#list-pull-requests-associated-with-a-commit | the push check |
| ESLint rules `no-empty`, `preserve-caught-error` (ESLint 10.16.0, read 2026-12-06) | https://eslint.org/docs/latest/rules/no-empty, https://eslint.org/docs/latest/rules/preserve-caught-error | the react retrofit |
