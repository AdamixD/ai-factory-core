# Feature Specification: One source of process rules, hotfix through the merge train, sync branch name

**Feature Branch**: `feat/203-process-rules`

**Created**: 2026-12-07

**Status**: Draft

**Input**: Issue #203 (type Task, T-11 of core's roadmap, epic E3 #183), Part 1 only, plus
issue #231 (deferred review findings R2-1 and R2-2 of #217). Process rules – branch types, the
base per type, when a process check skips a pull request, which spec directories are new, the
issue types a branch type takes, the sync branch name – live in several scripts, a bash script
and skills, and disagree in places (PoC-readiness review 2026-12-02, findings B-3, B-4, B-6).
A hotfix cannot reach `main` today: the merge train refuses every pull request into `main` that
is not a release. Parts 2–5 of #203 are roadmap items T-22 to T-25.

## Clarifications

### Session 2026-12-07 (maintainer, feature grilling of #203)

- Q: Scope of this pull request? → A: #203 Part 1 (B-3, issue type vs branch type in CI, B-4,
  B-6) and #231 (R2-1, R2-2). Parts 2–5 are T-22 to T-25 in `docs/roadmap.md`; bug #227, R8-1
  (cancelled-run match in `merge-pr.sh`), R4-1 of #268 (done), the UI catalogue,
  `stacks/react/`, `web/` and `generator/` are out of scope.
- Q: Where do the process rules live (B-3)? → A: a new standard-library module
  `scripts/ci/process_rules.py`: branch types; the branch pattern `<type>/<issue>-<slug>` whose
  slug segments are kebab-case words or a version that keeps its dots (the `SEGMENT` of
  `check_commits.py`; the router's pattern rejects dots today and imports the module instead);
  the base per type (`hotfix` → `main`, else `develop`; `spike` is never merged, `sync` is
  opened by product sync); the skip predicate of the process checks; the new spec directories;
  `ALLOWED_TYPES`; the sync branch name. The checks and the router import it.
- Q: `check_catalogue_changes.py`? → A: stays standalone, because product CI runs it as it is
  at the merge base; a documented exception, with a test that its copies of the rules equal the
  module.
- Q: The bash list of `create-feature-branch.sh`? → A: a test ties its types and its base per
  type to the module.
- Q: Skills that restate the base? → A: `af-pr` and `af-code-review` read it from
  `python3 scripts/factory_status.py --json` instead of restating it.
- Q: Issue type vs branch type in CI? → A: a new CI check fails a pull request whose linked
  issue (the branch's issue number) has a type its branch type does not take (`ALLOWED_TYPES`);
  an issue without a type passes (ADR-0043); an error of the GitHub API fails the check. It runs
  in core's pull request CI and, because product CI runs the commit check too, in the managed
  product CI.
- Q: Hotfix (B-4)? → A: the order of ADR-0006 stays: one `hotfix/` branch from `main`; first a
  pull request into `develop` (full path, review record), then a second pull request into
  `main` through the merge train's new `--hotfix`, which requires the head
  `hotfix/<N>-<slug>`, the base `main` and an already merged pull request from the same head
  branch into `develop`; squash; the title `fix: #N …` (no new commit type; `hotfix:` stays
  invalid). The router, `af-pr`, `af-triage`, `af-factory`'s `references/paths.md` and the
  constitution follow it. (Refined by the second session below.)
- Q: Sync branch name (B-6)? → A: `sync/<N>-core-vX.Y.Z`, decided by ADR-0064. The router,
  GR-GIT-003, the commit check, the glossary and the catalogue check's tests agree on it.
- Q: #231 R2-1? → A: one new ADR (status `proposed`) records both the hotfix through the train
  and that the review comment of a pull request into `main` has no gate line. It replaces only
  the "Review comment" contents of ADR-0041 for pull requests into `main`; the bodies of the
  accepted ADR-0041 and ADR-0006 are not edited.
- Q: #231 R2-2? → A: the review comment of a hotfix's second pull request (a `hotfix/` head
  into `main`) says hotfix, not release.

### Session 2026-12-07 (maintainer, hotfix branches)

- Q: GR-GIT-005 makes the pull request into `develop` contain `develop`'s tip, so one branch
  would carry `develop` into `main`. Which branches? → A: two. `hotfix/<N>-<slug>` from `main`
  stays clean: the work, the spec, the review record and the review rounds live there, and its
  pull request into `main` goes through `merge-pr.sh --hotfix`. Into `develop` goes a second
  branch `fix/<N>-<slug>`: the hotfix branch plus a merge of `develop` (its pull request meets
  GR-GIT-005; a merge commit needs no review round). `--hotfix` requires a merged pull request
  into `develop` for the same issue N (not the same head) and refuses a head that contains a
  commit of `develop` that `main` lacks. No history is rewritten; nothing depends on the
  "delete branch on merge" setting. Re-creating the hotfix branch with cherry-picks is rejected
  (ADR-0065).

### Design decisions (coordinator, within the answers above)

- `scripts/ci/sync_exemption.py` keeps its own `SYNC_BRANCH`, tied to the module by a test:
  product CI copies it from the merge base next to a check copied from the head, so it must work
  without the module (plan D1).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - One source of process rules (Priority: P1)

A maintainer who changes a process rule – a branch type, the base of a type, when a check
skips a pull request – changes it in one module; every check, the router and the branch script
follow it, and a test fails when a copy that must stay separate drifts.

**Why this priority**: the duplicates disagree today (dots in a branch slug, the sync name);
the other stories build on the module.

**Independent Test**: unit tests of the module; the existing tests of the checks and the
router pass unchanged; drift tests compare the catalogue check, the sync exemption helper and
the bash script with the module.

**Acceptance Scenarios**:

1. **Given** the branch `chore/204-release-v0.2.0`, **When** the router reads it, **Then** it
   reports type `chore` and issue 204 (today it reports no work branch).
2. **Given** the branch `sync/57-core-v0.2.0`, **When** the router, the commit check and the
   module read it, **Then** all three accept it as a `sync` branch of issue 57.
3. **Given** the catalogue check's release head, sync target or skip rule changed so it no
   longer equals the module, **When** the tests run, **Then** a test fails naming the copy.
4. **Given** `create-feature-branch.sh` lists a type the module does not have, or bases
   `hotfix` elsewhere than the module, **When** the tests run, **Then** a test fails.

---

### User Story 2 - CI refuses an issue of the wrong type (Priority: P1)

A pull request from `fix/42-…` whose issue 42 is a User Story fails a CI check that names the
issue, its type and the types a `fix/` branch takes; the router's gate and the check use the
same table.

**Why this priority**: only the router checks it today, and only when someone runs it.

**Independent Test**: unit tests of the check with a fake GitHub answer.

**Acceptance Scenarios**:

1. **Given** a `fix/` branch whose issue is a Bug, **Then** the check passes.
2. **Given** a `fix/` branch whose issue is a User Story, **Then** the check fails naming
   issue, type and allowed types.
3. **Given** an issue without a type, **Then** the check passes and says so (ADR-0043).
4. **Given** GitHub answers with an error (unknown issue, no permission, network), **Then**
   the check fails naming the error.
5. **Given** the release pull request (head `develop`), **Then** the check passes as not
   applicable.

---

### User Story 3 - A hotfix reaches `main` through the merge train (Priority: P1)

The maintainer does the work, the spec and the review on `hotfix/<N>-<slug>` from `main`.
`fix/<N>-<slug>` (the hotfix branch plus a merge of `develop`) goes into `develop` first through
the normal train. Then the pull request from `hotfix/<N>-<slug>` into `main` (title
`fix: #N …`) is merged with `scripts/merge-pr.sh <pr> --hotfix`. The router and `af-pr` lead
there; the train refuses anything that is not that case.

**Why this priority**: today no hotfix can reach production without bypassing the train.

**Independent Test**: a bash test of `merge-pr.sh --hotfix` with a fake `gh`; router tests.

**Acceptance Scenarios**:

1. **Given** an open pull request `hotfix/9-crash` → `main` titled `fix: #9 stop the crash`,
   a merged pull request `fix/9-crash` → `develop`, and a head without `develop`-only
   commits, **When** `merge-pr.sh <pr> --hotfix` runs, **Then** it squash-merges into `main`.
2. **Given** no merged pull request into `develop` for issue 9 (none, or only open or closed
   ones), **Then** it refuses (exit 1) and names the missing step.
3. **Given** a head that is not `hotfix/<N>-<slug>`, a base that is not `main`, or a title
   that is not `fix: #<N> …` with the branch's issue, **Then** it refuses (exit 1).
4. **Given** a pull request into `main` without `--hotfix` or `--release`, **Then** the refusal
   names both options.
5. **Given** a hotfix head that contains a commit of `develop` absent from `main`, **Then** it
   refuses (exit 1) and says that `develop` belongs on `fix/9-…`, not on the hotfix branch.
6. **Given** a reviewed `hotfix/9-crash` and no merged pull request into `develop` for issue 9,
   **When** the router runs, **Then** it reports the target `develop` and leads to creating
   `fix/9-crash` (the hotfix branch plus a merge of `develop`) and `af-pr` on it.
7. **Given** a `hotfix/9-crash` branch and a merged pull request into `develop` for issue 9,
   **When** the router runs online, **Then** it reports the target `main` and leads to `af-pr`
   and then `af-merge` with `--hotfix`.
8. **Given** `fix/9-crash` with the review record's last round on the hotfix commit and then a
   merge of `develop`, **Then** `Review record` passes without a new round.

---

### User Story 4 - The sync branch has one name (Priority: P2)

Every place that names the sync branch says `sync/<N>-core-vX.Y.Z` (ADR-0064): the module,
the router, GR-GIT-003, the commit check, the glossary and the catalogue check's tests.

**Why this priority**: the old name `sync/core-<version>` survives in the glossary and a test.

**Independent Test**: `grep` finds no `sync/core-` outside accepted ADRs and specs; the tests
use the decided name.

**Acceptance Scenarios**:

1. **Given** the glossary, **Then** "sync pull request" names `sync/<N>-core-vX.Y.Z`.
2. **Given** the catalogue check's test of a non-exempt `sync/` head, **Then** it uses a name
   of the decided form.

---

### User Story 5 - The review comment of a pull request into `main` (Priority: P2)

The review comment of the hotfix's second pull request says it is a hotfix whose change was
reviewed in its pull request into `develop`; a release keeps its line. The new ADR records that
a comment on a pull request into `main` has no gate line (#231 R2-1, R2-2).

**Why this priority**: the comment misnames a hotfix; the exception lives in no ADR.

**Independent Test**: `test_review_summary.py` renders both cases.

**Acceptance Scenarios**:

1. **Given** `--target-branch main --head-branch hotfix/9-crash`, **Then** the comment has the
   hotfix line, the footer and no gate line.
2. **Given** `--target-branch main --head-branch develop`, **Then** the comment is today's
   release comment, byte for byte.

### Edge Cases

- A branch slug with a version (`chore/204-release-v0.2.0`) is a work branch for the router,
  the commit check and the module alike.
- A `sync/` head that is not `sync/<N>-core-vX.Y.Z` (`sync/12-x`) is a valid branch name of type
  `sync` (GR-GIT-003) but never exempt (ADR-0042, ADR-0064).
- Product CI whose merge base has no `sync_exemption.py`: nothing is exempt, as today.
- The hotfix's develop pull request was merged, but the router runs `--offline`: it cannot see
  the merge and reports the base `develop`; online it reports `main`.
- The merge of `develop` into `fix/<N>-<slug>` conflicts: the maintainer resolves it in that
  merge commit; the resolution stays on `fix/`, never on the hotfix branch.
- `main` moved while the hotfix waited: the train updates `hotfix/<N>-<slug>` with `main` (no
  `develop` commit enters).
- A second hotfix before the next release: its `fix/` branch merges `develop`, which already
  has the first hotfix, so its pull request into `develop` shows only its own change.
- The issue-type check on a sync pull request: its issue is a Task or untyped; both pass.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: One standard-library module MUST hold the branch types, the branch pattern
  (slug segments: kebab-case words or a dotted version), the base per type, the integration
  and release branch names, the issue types per branch type, the sync branch name, the rule
  for new spec directories and the skip predicate of the process checks.
- **FR-002**: `check_spec_artifacts.py`, `check_review_record.py`, `review_summary.py`,
  `check_commits.py`, the new issue-type check and `factory_status.py` MUST import those rules
  from the module and keep no copy of them.
- **FR-003**: `check_catalogue_changes.py` and `sync_exemption.py` MAY keep copies (they run
  from the merge base); a test MUST fail when a copy differs from the module, and each MUST
  say why it is standalone.
- **FR-004**: A test MUST fail when the types or the per-type base of
  `create-feature-branch.sh` differ from the module (the script creates every type but `sync`).
- **FR-005**: A CI check MUST fail a pull request whose head branch's issue has a type not in
  `ALLOWED_TYPES` for the branch type, MUST pass an untyped issue and the release head, and
  MUST fail on any GitHub API error; it MUST run in core's pull request CI and in the managed
  product CI.
- **FR-006**: `scripts/merge-pr.sh --hotfix` MUST merge (squash) only a pull request with head
  `hotfix/<N>-<slug>`, base `main`, title `fix[(scope)][!]: #<N> …`, at least one merged pull
  request into `develop` from a head of the same issue N, and no commit of `develop` absent from
  `main` in the head; otherwise it MUST refuse with exit 1. `--hotfix` and `--release` MUST
  exclude each other; every other pull request into `main` MUST still be refused.
- **FR-007**: The router MUST report, for a `hotfix/` branch, the base of its next pull request
  (`develop`, through a `fix/<N>-<slug>` branch, until a pull request into `develop` for issue
  N is merged; then `main`), lead to creating `fix/<N>-<slug>` before that merge and to
  `--hotfix` after it.
- **FR-008**: `af-pr` and `af-code-review` MUST take the base from
  `python3 scripts/factory_status.py --json`; `af-pr`, `af-merge`, `af-triage`,
  `af-factory`'s `references/paths.md` and `references/status.md`, and the constitution MUST
  describe the hotfix route of FR-006 with its two branches.
- **FR-009**: The sync branch name MUST be `sync/<N>-core-vX.Y.Z` in the module, the router,
  GR-GIT-003, the commit check's documentation, `docs/GLOSSARY.md` and
  `scripts/tests/test_check_catalogue_changes.py`.
- **FR-010**: `review_summary.py` MUST render, for a pull request into `main` from a `hotfix/`
  head, a hotfix line instead of the release line, with no gate line; core's review workflow
  MUST pass the head branch to it.
- **FR-011**: A new ADR (status `proposed`) MUST record the hotfix route and the review comment
  of a pull request into `main`, replace only the "Review comment" contents of ADR-0041 for
  those pull requests, and leave the bodies of ADR-0041 and ADR-0006 unchanged.

### Key Entities

- **Process rules module** `scripts/ci/process_rules.py`: the rules of FR-001, managed into
  products with the checks.
- **Issue-type check** `scripts/ci/check_issue_type.py`: branch name and repository in, one
  verdict line out.
- **Hotfix branch** `hotfix/<N>-<slug>` from `main`: the work, spec and review record; its pull
  request into `main` (title `fix: #N …`) merges with `--hotfix`.
- **Develop branch of a hotfix** `fix/<N>-<slug>`: the hotfix branch plus a merge of `develop`;
  its pull request into `develop` merges first, through the normal train.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Each process rule of FR-001 has exactly one definition apart from the three
  documented copies (catalogue check, sync exemption helper, bash branch script), and a test
  fails when any of them drifts.
- **SC-002**: A pull request whose issue type does not fit its branch type fails CI in core and
  in a product; an untyped issue passes.
- **SC-003**: The merge train merges a hotfix into `main` only after its pull request into
  `develop` is merged, and refuses each of the five invalid cases of User Story 3.
- **SC-004**: No text outside accepted ADRs and existing specs names `sync/core-<version>`.
- **SC-005**: The unit and shell tests of FR-001–FR-010 pass in core CI; `check_doc_ids.py`
  passes with the new ADR.

## Assumptions

- GitHub's REST issue resource carries the issue type as `type.name`; `GITHUB_TOKEN` with
  `issues: read` can read it in a public repository and in a private one of the same owner.
- ADR-0064 (`proposed`) decides the sync branch name; this feature follows it.
- The checks run from a copy next to the module in product CI the same way they run next to
  `sync_exemption.py` today (`stacks/common/managed/ci.yml`, `review.yml`).

## Sources *(mandatory)*

| Source | Reference | Used for |
|---|---|---|
| Maintainer | feature grilling of #203 and the hotfix-branches decision, 2026-12-07 | every Clarification |
| #203, #231, #217 | issues (T-11 Part 1; deferred findings R2-1, R2-2) | scope, B-3, B-4, B-6, R2-1, R2-2 |
| ADR-0002, ADR-0006, ADR-0034, ADR-0040, ADR-0041, ADR-0042, ADR-0043, ADR-0064 | `docs/adr/` | train, hotfix order, defect path, issue types, review comment, sync exemption and name |
| GR-GIT-003, GR-GIT-005 | `policies/git/POLICY.md` | branch name, head contains the base tip |
| `scripts/ci/*.py`, `scripts/factory_status.py`, `scripts/merge-pr.sh`, `create-feature-branch.sh`, `.github/workflows/ci.yml`, `review.yml`, `stacks/common/managed/` | `develop` at 7ed873d | the duplicated rules and where CI runs them |
| GitHub REST: issues | https://docs.github.com/en/rest/issues/issues (checked 2026-12-07) | issue `type` |
