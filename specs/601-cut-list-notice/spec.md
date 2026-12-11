# Feature Specification: The cut-list notice only when GitHub actually cut a list (#601)

**Feature Branch**: `fix/601-cut-list-notice`

**Created**: 2026-12-11

**Status**: Draft

**Input**: Bug #601: the dashboard's notice "GitHub returned the first 100 records only; some pull
requests or files may be missing" shows on Overview, Work and the register pages even when nothing
the maintainer relies on is missing. It is raised as soon as a list fills its limit: a pull request
listing 100 files, or 100 open pull requests, in the snapshot and in the live layer alike. GitHub's
reply lists at most 100 files of a pull request, so a larger pull request loses files, and the
notice does not say which one. The read of open issues stops at 200 without any marker. The notice
must show only when a list was actually cut, and it must say what was cut.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - No notice when nothing is cut (Priority: P1)

The maintainer opens Overview, Work or a register page. When every GitHub list the dashboard reads
is complete, no cut-list notice shows, even when a list exactly fills its limit.

**Why this priority**: This is the defect the maintainer reported. On 2026-12-11 Overview showed the
notice although no real file of any open pull request was missing, and the notice made him doubt
the page.

**Independent Test**: Build the document from a GitHub that has exactly 100 open pull requests, 200
open issues and a pull request with exactly 100 changed files: the document marks no list as cut and
no page shows the notice.

**Acceptance Scenarios**:

1. **Given** exactly 100 open pull requests, **When** the document is built, **Then** all 100 are
   listed and the pull request list is not marked as cut.
2. **Given** exactly 200 open issues, **When** the document is built, **Then** the issue list is not
   marked as cut.
3. **Given** a pull request with exactly 100 changed files, **When** the document is built, **Then**
   its 100 files are listed and it is not marked as cut.
4. **Given** the live layer of the published dashboard reads exactly 100 open pull requests,
   **When** it overlays the snapshot, **Then** no notice shows.

---

### User Story 2 - A large pull request keeps all its files (Priority: P1)

A pull request that changes more than 100 files is listed with all of its files, so the collisions
between open pull requests and its spec directories are computed from the whole list.

**Why this priority**: A cut file list can hide a real collision between two open pull requests,
which the Work page exists to show (FR-33).

**Independent Test**: Build the document from a GitHub whose pull request has 116 changed files and
whose first reply lists 100 of them: the document lists all 116 and marks nothing as cut.

**Acceptance Scenarios**:

1. **Given** a pull request with 116 changed files, **When** the document is built, **Then** its
   files hold all 116 paths and no notice shows.
2. **Given** a pull request whose full file list cannot be read (the extra read fails, or GitHub
   lists fewer files than it counts), **When** the document is built, **Then** that pull request is
   marked as cut, and the notice names it.
3. **Given** a pull request with at most 100 files, **When** the document is built, **Then** no
   extra read is made for it.

---

### User Story 3 - The notice says what was cut (Priority: P2)

When a list was actually cut, the notice says which: the open pull requests, the open issues (bugs
and deferred findings may be missing), or the files of named pull requests.

**Why this priority**: The maintainer must be able to tell whether the cut affects what they are
looking at; a generic "100 records" does not.

**Independent Test**: Build documents with 101 open pull requests, 201 open issues and one pull
request whose file list stays cut: each page shows one line per cut list, in English and Polish.

**Acceptance Scenarios**:

1. **Given** 101 open pull requests, **When** the document is built, **Then** 100 are listed, the
   pull request list is marked as cut, and the notice says that only the first 100 open pull
   requests are shown.
2. **Given** 201 open issues, **When** the document is built, **Then** the bugs and deferred findings
   come from the first 200, the issue list is marked as cut, and the notice says bugs and deferred
   findings may be missing.
3. **Given** pull request #596 whose file list stays cut, **When** a page opens, **Then** the notice
   names #596 and says some of its files are missing.
4. **Given** the live layer sees more than 100 open pull requests, **When** it overlays the
   snapshot, **Then** the notice says that only the first 100 open pull requests are shown.

---

### Edge Cases

- GitHub counts more files than its full list returns (GitHub's file listing stops at 3,000 files):
  the pull request stays marked as cut and is named.
- GitHub gives no file count for a pull request: a first reply of 100 files triggers the full read,
  and the pull request is named only if that read fails.
- GitHub is unavailable or offline: the unavailable notice shows as today; no cut-list notice.
- The live layer overlays the snapshot: the snapshot's cut file lists of pull requests still open
  stay named; whether the pull request list is cut comes from the live read only, because the live
  read replaces the snapshot's list.
- Several lists are cut at once: one line per list in one notice.
- Polish: every line reads in Polish.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The document MUST mark the open pull request list as cut only when GitHub has more open
  pull requests than the document lists (more than 100), never when it has exactly 100.
- **FR-002**: The document MUST mark the open issue list as cut only when GitHub has more than 200
  open issues; the bugs and deferred findings come from the first 200.
- **FR-003**: The document MUST list every changed file of an open pull request whose first reply
  lists fewer files than the pull request changes, by reading its whole file list once, and only for
  such pull requests.
- **FR-004**: The document MUST name every open pull request whose file list is still shorter than
  its count of changed files after that read, and MUST NOT name a pull request whose list is complete.
- **FR-005**: The existing flag `github.truncated` MUST be true exactly when one of the lists of
  FR-001, FR-002 or FR-004 is cut; the schema describes the new fields; the schema number stays 2.
- **FR-006**: The live layer MUST mark its list of open pull requests as cut only when GitHub has more
  than 100 of them.
- **FR-007**: Overview, Work and the register pages MUST show the cut-list notice only when a list is
  cut, with one line per cut list naming it (the open pull requests, the open issues, or the pull
  requests with missing files by number), in English and Polish.
- **FR-008**: `docs/tech.md` MUST describe when a list counts as cut and the new fields.

### Key Entities

- **Cut lists**: which GitHub lists the document did not receive in full: the open pull requests
  (yes or no), the open issues (yes or no), and the open pull requests whose files are incomplete
  (their numbers).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: With every list at or below its limit, no page shows the cut-list notice (no notice in
  the tests at exactly 100 pull requests, 200 issues and 100 files).
- **SC-002**: A pull request with 116 changed files shows all 116 on the dashboard.
- **SC-003**: Every cut-list notice names the list or the pull requests it concerns; none says only
  "100 records".
- **SC-004**: The pages that show the notice pass the accessibility check with no violation.

## Assumptions

- A pull request that needs its full file list read is rare (today one, with a stale base on
  GitHub), so one extra read per such pull request keeps the snapshot's GitHub reads within the
  existing budget (ADR-0062: at most once a minute locally).
- The live layer does not read files (US-41); it only reports whether its own list of open pull
  requests is cut.
- The dashboard application and the contract script ship together (the dashboard bundle), so a new
  field needs no fallback for an older document.
- The collisions of a conflicting pull request whose GitHub comparison base is stale (#596 on
  2026-12-11) come from GitHub's diff and stay out of scope; updating the pull request clears them.

## Sources *(mandatory)*

**Jira**: –

| Source | Reference | Used for |
|---|---|---|
| #601 | issue, 2026-12-11 | the defect, the expected result and the acceptance criteria |
| #596 | pull request, 2026-12-11 (116 files on GitHub, 41 against `develop`) | the case that raised the notice |
| FR-33 | requirements register, accepted | the open pull requests, their files and collisions on one `dashboard.json` |
| ADR-0062 | accepted | the contract, its GitHub reads and their budget |
| ADR-0084 | accepted | the live layer overlaying the snapshot |
| specs/200-dashboard-contract | spec.md edge cases, plan.md | `github.truncated` at 100 open pull requests as merged |
| specs/436-live-dashboard | spec.md edge cases | the live layer's cut at 100 open pull requests as merged |
