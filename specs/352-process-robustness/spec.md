# Feature Specification: Process robustness

**Feature Branch**: `chore/352-process-robustness`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Issue #352 (type Task, roadmap T-25, epic E4 #277): process fixes Part 5 of #203 –
E-3 one `core.quotepath=off` helper for every script that reads paths from git, E-4
`generator/factory/init.py` from a dirty core working tree. Decisions D1–D3 settled at the
feature grilling with the maintainer on 2026-12-08 (relayed by the coordinating session).

## Clarifications

### Session 2026-12-08 (feature grilling, the maintainer's answers)

- Q (D1): How does one helper read paths from git? → A: `git -c core.quotepath=off …`, the output
  decoded as UTF-8, one path per line; a path git still quotes (a name with a control character,
  `"` or `\`) fails closed with an error that names it. Not `-z` on every call (each command's
  `-z` format differs, so every parser would change).
- Q (D2): Where does the helper live? → A: in `scripts/ci/process_rules.py`, the one standard
  library module the checks and the router already import (core ADR-0065); the two standalone
  copies (`check_catalogue_changes.py`, `sync_exemption.py`, run from the merge base in product
  CI) keep their inline option, and a test pins it. `scripts/update-pr-branch.sh` (bash) passes
  the option inline.
- Q (D3): What do `factory init` and `factory_stack.py add` do with a dirty core? → A: record
  `<sha>-dirty` (as `git describe --dirty`) when `git status --porcelain` of core is not empty
  (tracked changes or untracked, unignored files – init copies the working tree), print one
  warning line, and go on; no flag. In a product the router names a recorded `-dirty` revision as
  something to fix at the next product sync. Reason: running the template smoke before a commit
  is the everyday local case (AGENTS.md), a flag would be typed by reflex, and product sync from a
  release tag already refuses a dirty core.
- Q (at specify, from the code): Which record does the router read? → A: `.factory/factory.lock`
  (`core.commit`), the record product sync rewrites; `core-commit` in `.factory/factory.yaml` is
  the creation record that sync never rewrites, so a signal on it could never be cleared. Both get
  `-dirty` from a dirty init.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A non-ASCII file name does not break the process (Priority: P1)

A maintainer commits `docs/sources/Wymagania – wersja 2.md` (or any name outside ASCII). The lean
path, the review record, the contract check, the CI scope and the router read the name as it is
and decide as for an ASCII name.

**Why this priority**: today git prints such a name as `"docs/sources/Wymagania \342\200\223 …"`,
so `Spec artefacts` sees a path outside `docs/` and fails a lean pull request, and other checks
misjudge the file (#203 E-3). Products keep source material in Polish (constitution VIII).

**Independent Test**: tests in `scripts/tests/` that commit a non-ASCII file in a temporary
repository and run each switched reader.

**Acceptance Scenarios**:

1. **Given** a `docs/` branch whose only change is a non-ASCII file under `docs/`, **When**
   `Spec artefacts` runs, **Then** it treats the pull request as lean and passes.
2. **Given** that branch, **When** the router runs, **Then** it counts the one changed path and
   names the lean path (the router lists no changed paths; corrected at review round 1, R1-7).
3. **Given** a branch that changes a non-ASCII file under `contracts/` or `specs/<feature>/contracts/`,
   **When** `Contract` runs with `--base`, **Then** it sees the change as for an ASCII name.
4. **Given** a non-ASCII changed path, **When** `ci_scope.py`, `check_review_record.py`, the
   dashboard history or `next_id.py` read it, **Then** they get the name as written.
5. **Given** a C (ASCII) locale, **When** any of these readers runs on a UTF-8 name, **Then** it
   does not fail to decode.

---

### User Story 2 - A name git still quotes fails closed (Priority: P2)

A file name has a tab, a newline, `"` or `\`. Git quotes it even with the option off. The reader
stops with an error that names the quoted path instead of deciding on a wrong name.

**Why this priority**: rare, but a silent mis-parse could let a check pass on a wrong path.

**Independent Test**: a unit test of the helper on a repository with such a name.

**Acceptance Scenarios**:

1. **Given** a changed file `docs/a"b.md`, **When** the helper lists changed paths, **Then** it
   raises an error naming `"docs/a\"b.md"` and the calling check exits non-zero.

---

### User Story 3 - A product made from a dirty core says so (Priority: P2)

The maintainer runs the template smoke (`factory_init.py`) before committing a change in
`stacks/`. The product records `<sha>-dirty`, a warning line says the core tree is dirty, and in
such a product the router names the dirty revision as something the next product sync fixes.

**Why this priority**: today init records `HEAD` while copying uncommitted files, so a product
claims a core revision that does not contain what it got (#203 E-4).

**Independent Test**: `generator/tests/test_init.py` with a clean and a dirty core repository;
`scripts/tests/test_factory_status.py` with a product whose lock names a `-dirty` commit.

**Acceptance Scenarios**:

1. **Given** a clean core checkout, **When** `factory init` runs, **Then** `core-commit` is the
   full SHA of `HEAD` and no warning is printed.
2. **Given** a core with a modified tracked file, **When** `factory init` runs, **Then**
   `core-commit` in `.factory/factory.yaml`, `core.commit` in `.factory/factory.lock` and the
   manifest, and `core-commit` of `.factory/ui.lock.json` are `<sha>-dirty`, and one warning line
   names the dirty core.
3. **Given** a core with an untracked, unignored file, **When** `factory init` runs, **Then** the
   result is as in scenario 2; an ignored file alone leaves the tree clean.
4. **Given** a dirty core, **When** `factory_stack.py add --unreleased` runs, **Then** what it
   records is `<sha>-dirty` with the same warning; a release add keeps refusing a dirty core.
5. **Given** a product whose `.factory/factory.lock` `core.commit` ends in `-dirty`, **When** the
   router runs, **Then** `next` names product sync from a release tag as the fix, beside the next
   work (never a gate); **Given** a clean commit there, **Then** nothing is named.
6. **Given** a core that is not a git repository, **When** `factory init` runs, **Then** it still
   records `unknown`.

### Edge Cases

- Product sync from a release tag already refuses a dirty core; it stays unchanged, so a release
  sync never records `-dirty`.
- `--check` of product sync compares the lock it would write: a lock recorded `-dirty` differs from
  a check run on a clean tag, which is the intended signal.
- An empty diff gives an empty list, not `[""]`.
- `check_catalogue_changes.py`, `sync_exemption.py` and `ci_scope.py` keep the option inline
  (found at implement: CI copies `ci_scope.py` alone from the merge base).
- A name with a non-ASCII character and `"` is quoted by git and fails closed (User Story 2).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `scripts/ci/process_rules.py` MUST provide one helper that runs git with
  `-c core.quotepath=off`, decodes its output as UTF-8 regardless of the locale and returns the
  non-empty lines as paths, and MUST raise an error naming a path that git still quotes.
- **FR-002**: Every script of core that parses paths from git output MUST read them through that
  helper: `scripts/factory_status.py`, `scripts/factory_dashboard.py`, `scripts/next_id.py`,
  `scripts/ci/check_spec_artifacts.py`, `scripts/ci/check_contract.py`,
  `scripts/ci/check_review_record.py` and `scripts/ci/process_rules.py` itself; output read with
  `-z` (NUL separated) is already safe and stays as it is.
- **FR-003**: `scripts/ci/check_catalogue_changes.py`, `scripts/ci/sync_exemption.py` and
  `scripts/ci/ci_scope.py` (CI runs each as it is at the merge base, without the module) MUST pass
  the option inline (`ci_scope.py` also decodes UTF-8 and fails closed on a quoted name), and
  `scripts/tests/test_process_rules.py` MUST fail when one reads paths from git without it.
- **FR-004**: `scripts/update-pr-branch.sh` MUST list conflicted paths with
  `-c core.quotepath=off`.
- **FR-005**: The core revision that `factory init` and `factory_stack.py add` record MUST be
  `<sha>-dirty` when `git status --porcelain` of core is not empty, and the full SHA otherwise
  (`unknown` without git); each MUST print one warning line when it records `-dirty`.
- **FR-006**: Product sync from a release tag MUST keep refusing a dirty core.
- **FR-007**: In a product, the router (`factory_status.py`) MUST report a `.factory/factory.lock`
  `core.commit` that ends in `-dirty` in its state document and name product sync from a release
  tag in `next`, beside the next work, without a gate.
- **FR-008**: `docs/` MUST describe the helper and the dirty record where they describe the checks,
  init and the router's state document (`docs/tech.md`, `af-factory`'s status reference).

### Key Entities

- **Path reader**: the helper of FR-001 – its git arguments, the paths it returns, the error for a
  quoted path.
- **Core revision record**: `core-commit` in `.factory/factory.yaml` and `.factory/ui.lock.json`,
  `core.commit` in `.factory/factory.lock` and `.factory/manifest.json` – a SHA, `<sha>-dirty` or
  `unknown`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A lean pull request whose only change is one non-ASCII file under `docs/` passes
  `Spec artefacts` (today it fails).
- **SC-002**: `grep` finds no script of core outside the helper and the two standalone copies that
  parses paths from `git diff`, `ls-files`, `ls-tree`, `diff-tree` or `log --name-*` without
  `core.quotepath=off` or `-z`.
- **SC-003**: Every switched reader has at least one test with a non-ASCII name; the helper has a
  test for a quoted name.
- **SC-004**: A product initialised from a dirty core records `-dirty` in every core revision
  record, and the router names it until a release sync replaces the lock.

## Assumptions

- Git prints paths as UTF-8 bytes (the default `i18n` settings and macOS / Linux file names); a
  name that is not valid UTF-8 is out of scope and fails decoding loudly.
- `git status --porcelain` with git's default untracked-files mode is the definition of dirty; the
  ignored files that init may copy are not counted.
- Call sites in `stacks/fastapi/**` and `skills/af-fastapi/**` belong to US-32; any found there is
  reported to the coordinator, not changed here.
- No new ADR or FR: the change implements existing rules (ADR-0065 one source of process rules,
  ADR-0022 init) and #203; the decisions are recorded here and in #352.
- The FR-30 → FR-43 citation lines in `check_review_record.py` and `merge-pr.sh` belong to T-36
  and are not edited here.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #352 | 2026-12-08 | the item, scope and acceptance |
| #203 | Part 5, E-3 and E-4 | the defects and their "done when" |
| #98 | E-3 in `check_review_record.py` | the existing inline option |
| ADR-0065 | accepted | one module of process rules, the standalone copies |
| ADR-0022 | accepted | `factory init` and the product profile |
| ADR-0021 | accepted | product sync from a release tag |
| ADR-0064 | accepted | the standalone sync exemption, the core lock |
