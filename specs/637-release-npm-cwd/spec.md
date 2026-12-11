# Feature Specification: The release builds the dashboard asset from the dashboard directory, not with `npm --prefix` (#637)

**Feature Branch**: `fix/637-release-npm-cwd`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #637 (P1): `scripts/release.py publish` fails to build the dashboard asset because
`build_dashboard` runs `npm --prefix <worktree>/dashboard ci` and `npm --prefix … run build`; with Node 26.13.0 and
npm 11.20.0 `npm --prefix … ci` fails with "Missing: dashboard@0.0.0 from lock file" while `cd dashboard && npm ci`
succeeds. Fix: run both npm steps with the dashboard directory of the detached worktree as their working directory,
with no `--prefix`; keep the Node 26 check, the detached worktree of the target commit, the error messages and
"nothing created". A test pins the working directory and the arguments of both npm calls. The publication of
`v0.4.0`, already merged into `main` (`5fd8b3ec`, #636), waits on it.

## Clarifications

### Session 2026-12-11 (speckit-clarify; settled by the coordinator's brief, no open question for the maintainer)

- Q: Are the other `npm --prefix dashboard …` commands in the repository fixed too? → A: Only where they are in the
  scope of FR-32 / US-17 (the publish path); the others are listed in the plan with the reason they stay.
- Q: Does the fix change the release's behaviour beyond the working directory of the two npm steps? → A: No: the
  Node 26 check, the detached worktree, the arguments, the messages and "nothing created" stay word for word.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The maintainer publishes a release with its dashboard asset (Priority: P1)

The maintainer merges a release into `main` and the coordinator runs the publish step. The step builds the dashboard
of exactly the released commit, packs it as `ai-factory-dashboard-vX.Y.Z.tar.gz`, and goes on to the tag and the
GitHub Release, on a machine where installing the dashboard from its own directory works.

**Why this priority**: `v0.4.0` is the first release that builds the dashboard asset (US-17); publishing stops before
anything is created, so the release is blocked.

**Independent Test**: run the publish path's dashboard build with fake `node` and `npm` that record their working
directory and arguments: both npm steps run in the dashboard directory of the temporary worktree of the target
commit, with no `--prefix`; and, once, build the real asset of `main`'s release commit into a temporary directory
without tagging or publishing.

**Acceptance Scenarios**:

1. **Given** a release commit with a dashboard and Node 26, **When** publish builds the dashboard asset, **Then** the
   install step (`ci --no-audit --no-fund`) and the build step (`run build`) each run with the dashboard directory of
   the temporary worktree of that commit as their working directory, and neither names `--prefix`.
2. **Given** the same commit, **When** the build succeeds, **Then** the archive is packed from that directory's
   `dist`, as before, and the maintainer's working tree is never what is built.
3. **Given** a failing npm step, a missing `npm`, a Node other than 26 or a commit without a dashboard, **When**
   publish builds the asset, **Then** it refuses with the same message as before and creates nothing.

### Edge Cases

- The command is started from a directory that is not the dashboard (the repository root of a `develop` checkout):
  the npm steps still run in the worktree's dashboard directory, never in the caller's directory.
- The temporary worktree is removed after the build whether it succeeds or fails, as before.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The publish step MUST run the dashboard's install and build steps with the dashboard directory of the
  temporary worktree of the target commit as their working directory, without naming that directory through an
  option of the package manager.
- **FR-002**: The publish step MUST keep every other behaviour of the dashboard build: the Node 26 check, the
  detached worktree of exactly the target commit, the arguments of both steps, the refusal messages, "nothing
  created" on a refusal, the pack of `dist` and the removal of the worktree.
- **FR-003**: A test MUST pin the working directory and the arguments of both steps, so a return to a directory
  option fails the suite.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Publishing `v0.4.0` from `develop` on the maintainer's machine (Node 26.13.0, npm 11.20.0) builds the
  dashboard asset of `5fd8b3ec` without an error (0 refusals at the dashboard step).
- **SC-002**: The release tests fail if either step runs outside the worktree's dashboard directory or with a
  directory option.
- **SC-003**: Every other refusal of the dashboard build keeps its message word for word.

## Assumptions

- The defect is in how the package manager is pointed at the dashboard, not in the lock file: in the same worktree
  the install from the dashboard directory succeeds (#637).
- Other uses of `npm --prefix dashboard …` in the repository are commands a person or CI runs from the repository
  root (the `AGENTS.md` checks, the build hint of `scripts/factory_dashboard.py`, the CI workflows); they are out of
  scope of this fix and are recorded in the plan.
- FR-32 and the release asset rules of ADR-0060 and ADR-0062 stay as they are; no requirement changes.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #637 | issue body, 2026-12-11 | the defect, the versions, the expected result |
| FR-32 | `docs/requirements/requirements.md` | release publishing: the tag, the Release and its assets |
| FR-54 | `docs/requirements/requirements.md` | named by #637 with US-17 |
| US-17 | `docs/roadmap.md`, E7 (#379) | the dashboard in products, the asset |
| ADR-0062 | "Distribution to products" (accepted) | the dashboard bundle as a release asset |
| ADR-0060 | "Release assets" (accepted) | the asset list and the publish step |
| specs/541-dashboard-in-products | FR-001–FR-003 | `build_dashboard`: worktree of the target commit, Node 26, refusals |
