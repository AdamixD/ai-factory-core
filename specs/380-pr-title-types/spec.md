# Feature Specification: Consistent pull request titles (#380)

**Feature Branch**: `feat/380-pr-title-types`

**Created**: 2026-12-09

**Status**: Draft

**Input**: Roadmap item T-44 (issue #380, epic E7 #379): pull request titles follow one rule. The
title's type is tied to the branch type with a few allowed pairs, a `(scope)` is used only for
`release`, a long description gets a warning, and `af-pr` no longer copies the issue title. Today
`scripts/ci/check_commits.py` accepts any of eleven types and any scope whatever the branch, so a
title's type can disagree with its branch, and `cliff.toml` drops every scope from the release
notes. The stricter check also runs in products, so the change is breaking for them (ADR-0074) and
its pull request carries `!`. The maintainer approved the item on 2026-12-08 ("Tak, po wydaniu").

## Clarifications

### Session 2026-12-09 (feature grilling with the maintainer)

- Q: Which title types does each branch type allow? → A: `feat/` → `feat`, `fix` · `fix/` → `fix`,
  `ci`, `test`, `build` · `chore/` → `chore`, `ci`, `test`, `build` · `docs/` → `docs` ·
  `refactor/` → `refactor` · `hotfix/` → `fix` · `sync/` → `chore` · `spike/` → `chore` (a spike is
  never merged anyway, GR-GIT-006) · head `develop` (the release pull request into `main`) →
  `chore` only. `perf`, `style` and `revert` fit no branch and are no longer accepted in a title
  (`cliff.toml` puts `perf` with `refactor` anyway).
- Q: When is a `(scope)` allowed? → A: only as `chore(release)`, and it is required exactly on a
  release-prep branch `chore/<N>-release-vX.Y.Z` and on the release pull request from head
  `develop`; any other scope fails (for example the recent `fix(fastapi): …` titles: the area moves
  into the description).
- Q: Do the pairs and the scope rule apply to the branch's commits too? → A: no, to the pull
  request title only: it becomes the squash subject on `develop`. The branch's own commits keep
  today's syntax check, so a `test:` or `docs:` commit on a `feat/` branch still passes.
- Q: When does a long description warn? → A: when the description after `#<issue> ` is longer than
  70 characters, on the title only, as a warning that does not fail the check. `af-pr` writes the
  description as a short imperative phrase from the branch slug and the change, never the issue
  title, within 70 characters.
- Q: Where are the decisions recorded? → A: NFR-07 changes in place through change request CR-016
  (the ID reserved by the coordinating session), GR-GIT-001 in `policies/git/POLICY.md` is amended
  (policy version 0.4.0); no new ADR – the rule is a process rule built on ADR-0040, ADR-0043,
  ADR-0060 and ADR-0074.

### Session 2026-12-09 (after the grilling)

- Q: Is CR-016 accepted? → A: yes, the maintainer accepted CR-016 on 2026-12-09.
- Q: Review round 1 (R1-1): NFR-07 changed in place breaks constitution III and ADR-0007; a new row
  or an override? → A: a new row: NFR-13 (the ID reserved by the coordinating session) replaces
  NFR-07, which becomes `deprecated (→ NFR-13)`; the maintainer accepted NFR-13's wording, so this
  pull request sets it `implemented`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A title's type agrees with its branch (Priority: P1)

A maintainer or agent opens a pull request. CI `Commit messages` checks the title against the head
branch: a type outside the branch type's allowed pairs fails with a message that names the branch
type, the title's type and the allowed types; an allowed pair passes.

**Why this priority**: the type drives the release notes and the version bump (ADR-0060); a `docs:`
title on a `feat/` branch hides a feature from the changelog and from the minor bump.

**Independent Test**: run the check with a title and a head branch for every pair of the table and
for pairs outside it; each allowed pair passes, each other pair fails naming GR-GIT-001.

**Acceptance Scenarios**:

1. **Given** head `feat/12-router`, **When** the title is `feat: #12 add the router` or
   `fix: #12 repair the router`, **Then** the check passes.
2. **Given** head `feat/12-router`, **When** the title is `docs: #12 describe the router`,
   **Then** the check fails and names `feat/` and its allowed types `feat, fix`.
3. **Given** head `chore/30-ci-cache`, **When** the title is `ci: #30 cache uv`, **Then** it passes.
4. **Given** head `hotfix/41-login`, **When** the title is `fix: #41 accept the new token`,
   **Then** it passes; `hotfix: #41 …` fails as today.
5. **Given** head `refactor/50-gates`, **When** the title is `perf: #50 speed up the gates`,
   **Then** it fails: `perf` is in no pair.
6. **Given** head `develop` into `main`, **When** the title is `chore(release): #409 v0.3.4`,
   **Then** it passes; `feat: #409 v0.3.4` fails.

---

### User Story 2 - A scope means a release, and nothing else (Priority: P1)

A title carries a `(scope)` only when it is a release: `chore(release)` on a release-prep branch
and on the release pull request. Any other scope fails, so no area name is lost when `cliff.toml`
drops the scope from the notes; a release title without its scope fails too, because
`scripts/release.py` and the merge train find the release by that title.

**Why this priority**: the release tooling depends on the exact release title, and every other
scope silently disappears from the changelog.

**Independent Test**: run the check with scoped and unscoped titles on release and non-release
branches.

**Acceptance Scenarios**:

1. **Given** head `fix/403-gate3-invariant-refusal`, **When** the title is
   `fix(fastapi): #403 accept an invariant's refusal`, **Then** the check fails naming the scope
   rule.
2. **Given** head `chore/409-release-v0.3.4`, **When** the title is `chore(release): #409 v0.3.4`,
   **Then** it passes; `chore: #409 v0.3.4` fails because the release scope is missing.
3. **Given** head `chore/30-ci-cache`, **When** the title is `chore(release): #30 cache uv`,
   **Then** it fails: the branch is not a release-prep branch.

---

### User Story 3 - A short title, written for the change (Priority: P2)

`af-pr` derives the title from the branch and the change, never by copying the issue title, and
keeps the description within 70 characters. When a title's description is longer, CI shows a
warning in the run without failing it.

**Why this priority**: a long subject is harder to read in `git log` and the changelog, but it is
not wrong, so it only warns.

**Independent Test**: run the check with a description of 70 and of 71 characters; the first gives
no warning, the second a warning, and both pass.

**Acceptance Scenarios**:

1. **Given** a valid title whose description has 71 characters, **When** the check runs, **Then**
   it prints a warning with the length and the limit and exits successfully.
2. **Given** `af-pr` on branch `feat/380-pr-title-types` for issue "T-44 Consistent pull request
   titles", **When** it proposes the title, **Then** the description is written from the change
   (for example `tie pull request titles to branch types`), not the issue title.

---

### User Story 4 - Products get the same check by sync (Priority: P2)

A product receives the stricter check and its CI wiring through the next product sync from a
release tag. The sync pull request (`sync/<N>-core-vX.Y.Z`, titled `chore: #<N> sync
ai-factory-core vX.Y.Z`) passes the new check, and the core release notes mark the change as
breaking.

**Why this priority**: the check is managed: products cannot opt out, so they must learn of it.

**Independent Test**: the init smoke creates a product whose CI runs the title check with the head
branch; the sync pull request's title passes for its branch.

**Acceptance Scenarios**:

1. **Given** a product synced from the release that ships this change, **When** a pull request
   titled `feat(api): #57 add formula versions` runs CI, **Then** `Commit messages` fails naming the
   scope rule.

### Edge Cases

- The head branch is not a valid work branch name (it already fails GR-GIT-003): the title check
  reports the branch error and does not add a pairing error for it.
- The check runs locally with `--title` but without `--head-branch`: it checks the syntax, allows
  no scope but `chore(release)` and warns on length; the pairing and the release-branch requirement
  need the branch and are skipped.
- A breaking title keeps its `!` after the scope or type: `feat!: #12 …`, `chore(release)!` never
  occurs (a release carries no change of its own).
- The pull request from `hotfix/<N>-<slug>` into `main` and its follow-up `fix/<N>-<slug>` into
  `develop` are both titled `fix: #<N> …` (ADR-0065); both pass.
- Commits inside the branch keep the current rule: all eleven types and any scope still pass there.
- The description length counts characters (not bytes) after `#<issue> `; the squash suffix
  ` (#<pull request>)` added by the merge train is not counted.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The title check MUST accept a pull request title only when its type is one of the
  types allowed for the head branch's type: `feat` → `feat`, `fix`; `fix` → `fix`, `ci`, `test`,
  `build`; `chore` → `chore`, `ci`, `test`, `build`; `docs` → `docs`; `refactor` → `refactor`;
  `hotfix` → `fix`; `sync` → `chore`; `spike` → `chore`; head `develop` → `chore`.
- **FR-002**: The title check MUST accept a `(scope)` only when it is `(release)` with type `chore`
  on a release-prep branch `chore/<N>-release-vX.Y.Z` or head `develop`, and MUST require
  `chore(release)` on those two heads.
- **FR-003**: A failure MUST cite GR-GIT-001 and name what to change: the branch type with its
  allowed types, or the scope rule.
- **FR-004**: The pairs and the scope rule MUST apply to the pull request title only; the subjects
  of the branch's non-merge commits MUST keep today's syntax check.
- **FR-005**: The title check MUST warn, without failing, when the description after `#<issue> ` is
  longer than 70 characters, naming the length and the limit.
- **FR-006**: CI `Commit messages` MUST give the title check the head branch, in core and in the
  workflow products receive (`stacks/common/managed/ci.yml`).
- **FR-007**: The pairs MUST have one definition, next to the branch rules in
  `scripts/ci/process_rules.py` (ADR-0065), which the title check imports.
- **FR-008**: `af-pr` MUST derive the title's type from the branch by the pairs and write the
  description from the branch slug and the change, never copying the issue title, within 70
  characters.
- **FR-009**: GR-GIT-001 MUST state the pairs, the scope rule and the length warning with correct
  and incorrect examples; NFR-13 MUST replace NFR-07 through CR-016; `docs/` that describe the
  title rule MUST say the same.
- **FR-010**: The pull request MUST carry `!` and its description MUST tell a product what to do:
  retitle open pull requests whose title has a scope or a type outside the pairs.

### Key Entities

- **Branch type → title types**: the table of FR-001; the head `develop` stands for the release
  pull request into `main`.
- **Release title**: `chore(release): #<issue> vX.Y.Z`, the one scoped title.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Replaying the 182 merged pull request titles of core against their head branches fails
  exactly the 5 titles with a scope other than `release` (`fix(fastapi)` ×4, `feat(fastapi)!` ×1)
  and the release pull request of v0.1.0 (#215, `chore: #192 release v0.1.0`, before ADR-0060 fixed
  the release title), and no other.
- **SC-002**: Every allowed pair of FR-001 and at least one forbidden pair per branch type is
  covered by a unit test.
- **SC-003**: A title whose description is 71 characters or longer produces exactly one warning and
  a passing result.
- **SC-004**: The init smoke's product runs the title check with the head branch.

## Assumptions

- The release-prep branch is always named `chore/<N>-release-vX.Y.Z` (it comes from
  `scripts/release.py prepare`), and the merge train and `release.py` keep finding the release by
  the title `chore(release): #<N> vX.Y.Z`.
- Product sync keeps titling its pull request `chore: #<N> sync ai-factory-core vX.Y.Z`.
- Checking the branch name before the first push stays in T-41 (#373).
- The consistency guard of T-41 and the E8 sessions also touch `docs/roadmap.md` and the
  requirement registers; this feature changes only NFR-07, NFR-13, CR-016 and T-44's roadmap row there.

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| #380 | issue body, 2026-12-08 | scope, the pairs named there, the acceptance |
| NFR-07, NFR-13 | `docs/requirements/requirements.md` | NFR-13 replaces NFR-07 through CR-016 |
| ADR-0040, ADR-0043 | accepted | issue types and branch types the pairs build on |
| ADR-0060 | accepted | `cliff.toml` drops scopes; the release title the tooling finds |
| ADR-0065 | accepted | hotfix titles `fix: #<N> …`; process rules have one definition |
| ADR-0074 | accepted | the change is breaking for products and carries `!` |
| T-44 | `docs/roadmap.md`, E7 | the roadmap item this spec delivers |
